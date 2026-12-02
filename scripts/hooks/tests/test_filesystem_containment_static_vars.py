#!/usr/bin/env python3
"""Static-variable resolution in the filesystem containment scanner (2026-12-01).

Before: any write target spelled with a shell variable was refused, even when the same
command assigned that variable a literal allowed path one segment earlier
(`S=/tmp/.../scratchpad && mkdir -p $S && git diff > $S/x`). 2,858 containment blocks in
two months, a large class of them this shape.

After: a `$NAME` / `${NAME}` write target resolves when the command text alone proves the
value (rule: filesystem_containment_scan.static_variables) and the resolved literal then
takes the UNCHANGED realpath + roots + allowlist decision. Everything else stays refused.

Three groups, because each proves something different:
  * ALLOWED  - each newly-permitted form, resolved to an allowed root;
  * OUTSIDE  - the same forms resolved to a path outside the roots are still BLOCKED
               (proves the allow/deny decision, not the resolver, has the last word);
  * REFUSED  - one case per refusal class, each must give `unresolvable_target`
               (proves the resolver declines when it cannot PROVE the value).

Run: python3 -m pytest -q -p no:cacheprovider scripts/hooks/tests/test_filesystem_containment_static_vars.py
"""

from __future__ import annotations

import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]
HOOKS = REPO_ROOT / "scripts" / "hooks"
SCANNER = HOOKS / "filesystem_containment_scan.py"

sys.path.insert(0, str(HOOKS))
import filesystem_containment_scan as fs  # noqa: E402

OK = "/workspace/scratch-sv"          # inside the roots
OK2 = "/mnt/raid0/llm/tmp/sv"         # inside the roots
OUT = "/etc"                          # outside every root and not allowlisted


def scan(cmd: str, cwd: str = "/workspace") -> dict:
    return fs.scan_command(cmd, cwd=cwd)


class Base(unittest.TestCase):
    def allowed(self, cmd: str, cwd: str = "/workspace"):
        v = scan(cmd, cwd)
        self.assertEqual(v.get("verdict"), "allowed", f"expected ALLOWED: {cmd!r} -> {v}")

    def blocked(self, cmd: str, code: str | None = None, cwd: str = "/workspace"):
        v = scan(cmd, cwd)
        self.assertNotEqual(v.get("verdict"), "allowed", f"expected BLOCKED: {cmd!r}")
        if code:
            self.assertEqual(v.get("code"), code, f"{cmd!r} -> {v}")

    def refused_unresolvable(self, cmd: str, cwd: str = "/workspace"):
        self.blocked(cmd, "unresolvable_target", cwd)


class TestResolvedToAllowedRoot(Base):
    """Each newly-allowed form."""

    def test_incident_command(self):
        self.allowed("S=/tmp/claude-1000/-workspace/abc/scratchpad && mkdir -p $S "
                     "&& git diff HEAD > $S/closed.txt")

    def test_plain_assignment_semicolon(self):
        self.allowed(f"S={OK}; echo hi > $S/x")

    def test_assignment_newline(self):
        self.allowed(f"S={OK}\necho hi > $S/x")

    def test_braced_use(self):
        self.allowed(f"S={OK}; echo hi > ${{S}}/x")

    def test_double_quoted_value(self):
        self.allowed(f'S="{OK}"; echo hi > $S/x')

    def test_single_quoted_value(self):
        self.allowed(f"S='{OK}'; echo hi > $S/x")

    def test_export_and_readonly(self):
        for kw in ("export", "readonly"):
            with self.subTest(kw=kw):
                self.allowed(f"{kw} S={OK}; echo hi > $S/x")

    def test_local_is_refused_because_top_level_local_assigns_nothing(self):
        # bash: `local: can only be used in a function` -> S stays unset, `$S/x` is `/x`
        self.refused_unresolvable(f"local S={OK}; echo hi > $S/x")
        self.refused_unresolvable(f"local S={OK}; echo hi > $S/etc/passwd")
        self.refused_unresolvable(f"f() {{ local S={OK}; echo hi > $S/x; }}; f")

    def test_several_assignments_one_segment(self):
        self.allowed(f"A={OK} B={OK2}; echo a > $A/x; echo b > $B/y")

    def test_value_other_roots(self):
        for root in ("/mnt/raid0/llm/x", "/workspace/y", "/tmp/z", "/tmp/opencode/q"):
            with self.subTest(root=root):
                self.allowed(f"S={root}; mkdir -p $S/sub")

    def test_append_and_clobber_redirects(self):
        self.allowed(f"S={OK}; echo a >> $S/log; echo b >| $S/log; ls 2> $S/err")

    def test_write_verbs(self):
        for verb in ("mkdir -p $S/d", "touch $S/f", "cp /etc/hostname $S/h",
                     "mv $S/a $S/b", "tee $S/t", "rm -f $S/f", "chmod 644 $S/f",
                     "tar -C $S -xf /dev/null", "install -d $S/i"):
            with self.subTest(verb=verb):
                self.allowed(f"S={OK}; {verb}")

    def test_chain_through_other_variable(self):
        self.allowed(f"B={OK}; S=$B/sub; echo hi > $S/x")
        self.allowed(f"B={OK} && S=${{B}}/sub && echo hi > $S/x")

    def test_and_after_assignment_still_unconditional(self):
        self.allowed(f"A={OK} && B={OK2}; echo hi > $B/x")

    def test_use_in_pipeline_stage_and_loop_and_if(self):
        self.allowed(f"S={OK}; echo hi | tee $S/x")
        self.allowed(f"S={OK}; for i in 1 2; do echo hi > $S/x; done")
        self.allowed(f"S={OK}; if true; then echo hi > $S/x; fi")

    def test_heredoc_body_naming_the_variable_is_data(self):
        self.allowed(f"S={OK}\ncat > $S/f <<'EOF'\nS=/etc\nread S\nEOF\n")

    def test_relative_value_resolves_against_virtual_cwd(self):
        self.allowed("S=out; echo hi > $S/x", cwd="/workspace")
        self.allowed(f"S=out; cd {OK2} && echo hi > $S/x", cwd="/etc")

    def test_cli_exit_codes(self):
        res = subprocess.run([sys.executable, str(SCANNER), "--command",
                              f"S={OK}; echo hi > $S/x", "--cwd", "/workspace"],
                             capture_output=True, text=True, timeout=60)
        self.assertEqual(res.returncode, 0, res.stderr)
        res = subprocess.run([sys.executable, str(SCANNER), "--command",
                              f"S={OUT}; echo hi > $S/x", "--cwd", "/workspace"],
                             capture_output=True, text=True, timeout=60)
        self.assertEqual(res.returncode, 2, res.stderr)


class TestResolvedOutsideStillBlocked(Base):
    """The resolved literal goes through the EXISTING decision: out-of-root is refused."""

    def test_same_forms_resolving_outside(self):
        for cmd in (f"S={OUT}; echo hi > $S/x", f"S={OUT} && mkdir -p $S && echo hi > $S/x",
                    f"S={OUT}; echo hi > ${{S}}/x", f'S="{OUT}"; echo hi > $S/x',
                    f"S='{OUT}'; echo hi > $S/x", f"export S={OUT}; echo hi > $S/x",
                    f"B={OUT}; S=$B/sub; echo hi > $S/x", "S=/mnt/bigdisk; mkdir $S/x",
                    "S=/opt/x; cp a $S/", f"S={OUT}; tee $S/passwd", f"S={OUT}; rm -rf $S/x"):
            with self.subTest(cmd=cmd):
                self.blocked(cmd, "write_outside_containment_root")

    def test_dotdot_traversal(self):
        self.blocked(f"S={OK}/../../../etc; echo hi > $S/x", "write_outside_containment_root")
        self.blocked("S=/tmp/../etc; echo hi > $S/x", "write_outside_containment_root")
        self.blocked("S=/workspace/..; echo hi > $S/etc/x", "write_outside_containment_root")

    def test_relative_value_after_cd_outside(self):
        self.blocked("S=out; cd /etc && echo hi > $S/x", "write_outside_containment_root")

    def test_symlink_looking_path(self):
        with tempfile.TemporaryDirectory(dir="/tmp") as d:
            os.symlink("/etc", os.path.join(d, "link"))
            self.blocked(f"S={d}/link; echo hi > $S/x", "write_outside_containment_root")
            self.blocked(f"S={d}/link/sub; mkdir $S", "write_outside_containment_root")

    def test_link_made_in_same_command_is_followed_through_the_variable(self):
        with tempfile.TemporaryDirectory(dir="/tmp") as d:
            self.refused_unresolvable(f"S={d}; ln -s /etc $S/l && echo hi > $S/l/x")

    def test_class_a_is_untouched(self):
        self.blocked(f"S={OK}; mount /dev/sdb1 $S", "host_level_privileged_operation")

    def test_one_bad_target_among_good_ones(self):
        self.blocked(f"S={OK}; echo a > $S/x; echo b > /etc/x", "write_outside_containment_root")

    def test_literal_path_behaviour_unchanged(self):
        self.allowed(f"echo hi > {OK}/x")
        self.blocked("echo hi > /etc/x", "write_outside_containment_root")


class TestRefusals(Base):
    """One case per refusal class: the value is not PROVABLE, so it stays refused."""

    def test_never_assigned(self):
        self.refused_unresolvable("echo hi > $S/x")
        self.refused_unresolvable(f"mkdir -p $DEST/x; S={OK}")

    def test_assignment_after_use(self):
        self.refused_unresolvable(f"echo hi > $S/x; S={OK}")
        self.refused_unresolvable(f"echo hi > $S/x && S={OK}")

    def test_assignment_in_same_segment_as_use(self):
        self.refused_unresolvable(f"S={OK} tee $S/x")        # prefix assignment: not yet set
        self.refused_unresolvable(f"S={OK} echo hi > $S/x")
        self.refused_unresolvable(f"S={OK} > $S/x")           # pure assignment, redirect in it
        self.refused_unresolvable(f"export S={OK} 2> $S/err")

    def test_assigned_twice(self):
        self.refused_unresolvable(f"S={OK}; S={OK2}; echo hi > $S/x")
        self.refused_unresolvable(f"S={OK}; echo hi > $S/x; S={OK2}")
        self.refused_unresolvable(f"S={OK}\nS={OK}\necho hi > $S/x")

    def test_reassignment_between_definition_and_use_adversarial(self):
        self.refused_unresolvable(f"S={OK}; S={OUT}; echo hi > $S/x")
        self.refused_unresolvable(f"S={OK}; mkdir x; S={OUT}; echo hi > $S/x")
        self.refused_unresolvable(f"S={OK}; S+=/y; echo hi > $S/x")
        self.refused_unresolvable(f"S={OK}; S[0]=/y; echo hi > $S/x")
        self.refused_unresolvable(f"export S={OK}; export S={OUT}; echo hi > $S/x")

    def test_same_name_assigned_in_subshell(self):
        self.refused_unresolvable(f"S={OK}; (S={OUT}); echo hi > $S/x")
        self.refused_unresolvable(f"(S={OK}); echo hi > $S/x")
        self.refused_unresolvable(f"S={OK}; x=$(S={OUT}); echo hi > $S/x")
        self.refused_unresolvable(f"S={OK}; `S={OUT}`; echo hi > $S/x")

    def test_assigned_inside_function(self):
        self.refused_unresolvable(f"f() {{ S={OK}; }}; f; echo hi > $S/x")
        self.refused_unresolvable(f"function f {{ S={OK}; }}; f; echo hi > $S/x")
        self.refused_unresolvable(f"S={OK}; f() {{ S={OUT}; }}; f; echo hi > $S/x")

    def test_assigned_inside_brace_group(self):
        self.refused_unresolvable(f"{{ S={OK}; }}; echo hi > $S/x")

    def test_assigned_inside_loop(self):
        self.refused_unresolvable(f"for i in 1; do S={OK}; done; echo hi > $S/x")
        self.refused_unresolvable(f"while true; do S={OK}; break; done; echo hi > $S/x")
        self.refused_unresolvable(f"for i in 1; do\nS={OK}\ndone\necho hi > $S/x")
        self.refused_unresolvable(f"for S in {OK}; do echo hi > $S/x; done")

    def test_assigned_inside_conditional_branch(self):
        self.refused_unresolvable(f"if true; then S={OK}; fi; echo hi > $S/x")
        self.refused_unresolvable(f"if true; then\n  S={OK}\nfi\necho hi > $S/x")
        self.refused_unresolvable(f"case x in x) S={OK};; esac; echo hi > $S/x")
        self.refused_unresolvable(f"true && S={OK}; echo hi > $S/x")
        self.refused_unresolvable(f"false || S={OK}; echo hi > $S/x")
        self.refused_unresolvable(f"mkdir -p {OK}/m && S={OK}; echo hi > $S/x")

    def test_assigned_in_background_or_pipeline_stage(self):
        self.refused_unresolvable(f"S={OK} & echo hi > $S/x")
        self.refused_unresolvable(f"S={OK} | cat; echo hi > $S/x")
        self.refused_unresolvable(f"true | S={OK}; echo hi > $S/x")

    def test_stray_close_keyword_cannot_fake_top_level(self):
        # a close the scan never saw opened -> resolve nothing
        self.refused_unresolvable(f"done; S={OK}; echo hi > $S/x")
        self.refused_unresolvable(f"for i in 1; do\n\"done\"\nS={OK}\ndone; echo hi > $S/x")

    def test_command_substitution_in_value(self):
        self.refused_unresolvable(f"S={OK}/$(id); echo hi > $S/x")
        self.refused_unresolvable(f"S=`pwd`; echo hi > $S/x")
        self.refused_unresolvable(f"S=$(pwd); echo hi > $S/x")
        self.refused_unresolvable(f'S="{OK}/$(id)"; echo hi > $S/x')

    def test_read_builtin(self):
        self.refused_unresolvable(f"S={OK}; read S; echo hi > $S/x")
        self.refused_unresolvable(f"S={OK}; read -r X; echo hi > $S/x")      # dynamic-name risk
        self.refused_unresolvable(f"read S <<< {OK}; echo hi > $S/x")

    def test_loop_variable(self):
        self.refused_unresolvable("for d in a b; do echo hi > $d/x; done")
        self.refused_unresolvable(f"S={OK}; for d in a; do echo hi > $S/$d; done")
        self.refused_unresolvable("while read d; do echo hi > $d; done < list")

    def test_eval_and_source(self):
        self.refused_unresolvable(f"S={OK}; eval 'S={OUT}'; echo hi > $S/x")
        self.refused_unresolvable(f"S={OK}; eval \"$X\"; echo hi > $S/x")
        self.refused_unresolvable(f"S={OK}; source ./env.sh; echo hi > $S/x")
        self.refused_unresolvable(f"S={OK}; . ./env.sh; echo hi > $S/x")
        self.refused_unresolvable(f"S={OK}; builtin eval \"$X\"; echo hi > $S/x")

    def test_arithmetic(self):
        self.refused_unresolvable(f"S={OK}; (( S = 1 )); echo hi > $S/x")
        self.refused_unresolvable(f"S={OK}; let S=1; echo hi > $S/x")
        self.refused_unresolvable(f"S=$((1+1)); echo hi > $S/x")
        self.refused_unresolvable(f"S={OK}; (( y = 1 )); echo hi > $S/x")
        self.refused_unresolvable(f"S={OK}; [[ $a -eq $b ]]; echo hi > $S/x")

    def test_parameter_expansion_operators(self):
        for use in ("${S:-/x}", "${S:=/x}", "${S%/*}/x", "${S#/}/x", "${S/a/b}/x", "${S^^}/x",
                    "${S:1}/x", "${S:?}/x", "${S+x}/x", "${#S}", "${S[0]}/x"):
            with self.subTest(use=use):
                self.refused_unresolvable(f"S={OK}; echo hi > {use}")
        self.refused_unresolvable(f"echo hi > ${{T:-{OK}}}/x")                  # never assigned
        self.refused_unresolvable(f"S={OK}; echo ${{S:=/etc}}; echo hi > $S/x")  # rebinding op

    def test_indirect_expansion(self):
        self.refused_unresolvable(f"S={OK}; R=S; echo hi > ${{!R}}/x")
        self.refused_unresolvable(f"S={OK}; echo hi > ${{!S}}/x")
        self.refused_unresolvable(f"S={OK}; declare -n R=S; R={OUT}; echo hi > $S/x")
        self.refused_unresolvable(f"S={OK}; printf -v S %s {OUT}; echo hi > $S/x")
        self.refused_unresolvable(f"S={OK}; R=S; printf -v $R %s {OUT}; echo hi > $S/x")
        self.refused_unresolvable(f"S={OK}; export \"$R=x\"; echo hi > $S/x")
        self.refused_unresolvable(f"S={OK}; export -n S; echo hi > $S/x")
        self.refused_unresolvable(f"S={OK}; local -n R=S; echo hi > $S/x")

    def test_positional_and_special_parameters(self):
        for use in ("$1", "$@", "${1}/x", "$0", "$#", "$$/x", "$?", "$*"):
            with self.subTest(use=use):
                self.refused_unresolvable(f"echo hi > {use}")
                self.refused_unresolvable(f"S={OK}; echo hi > {use}")

    def test_environment_variables_not_assigned_in_command(self):
        for use in ("$PWD/x", "$TMPDIR/x", "$USER/x", "$OLDPWD", "$PATH"):
            with self.subTest(use=use):
                self.refused_unresolvable(f"echo hi > {use}")
        self.refused_unresolvable(f"S={OK}; echo hi > $T/x")                  # other name
        self.refused_unresolvable(f"S={OK}; echo hi > $SS/x")                 # longer name
        self.refused_unresolvable(f"S={OK}; echo hi > $S_OUT/x")

    def test_value_referencing_environment_or_unresolvable_variable(self):
        self.refused_unresolvable(f"S=$HOME/.claude; echo hi > $S/x")
        self.refused_unresolvable(f"S=$TMPDIR/x; echo hi > $S/x")
        self.refused_unresolvable(f"S=$S/x; echo hi > $S/y")                  # self reference
        self.refused_unresolvable(f"A=$B; B={OK}; echo hi > $A/x")            # forward reference
        self.refused_unresolvable(f"S=${{U:-{OK}}}; echo hi > $S/x")
        self.refused_unresolvable(f"S={OK} T=$S; echo hi > $T/x")             # same segment

    def test_value_with_glob_tilde_brace_space_quote_or_escape(self):
        for val in (f"{OK}/*", f"{OK}/?", f"{OK}/[ab]", "~/x", "~", f"{OK}/{{a,b}}",
                    f'"{OK}/a b"', f"{OK}/a\\ b", f'"{OK}/a;b"', f"'{OK}'/$X", f"{OK}/a'b'$X",
                    "", f"{OK}/\\*", f"{OK}/#x", f"{OK}/a!"):
            with self.subTest(val=val):
                self.refused_unresolvable(f"S={val}; echo hi > $S/x")

    def test_value_that_is_a_dash_option(self):
        self.refused_unresolvable("S=-rf; rm $S")

    def test_quoting_tricks_on_the_use(self):
        # lex() turns the `$` of "$S" and '$S' into the same stand-in; both stay refused
        self.refused_unresolvable(f'S={OK}; echo hi > "$S"/x')
        self.refused_unresolvable(f'S={OK}; echo hi > "$S/x"')
        self.refused_unresolvable(f"S={OK}; echo hi > '$S/x'")
        self.refused_unresolvable(f"S={OK}; echo hi > \\$S/x")
        self.refused_unresolvable(f"S={OK}; echo hi > $'$S'/x")
        self.refused_unresolvable(f'S={OK}; echo hi > "${{S}}"/x')
        self.refused_unresolvable(f'S={OK}; mkdir -p "$S"')

    def test_quoting_tricks_on_the_assignment(self):
        self.refused_unresolvable(f"'S'={OK}; echo hi > $S/x")      # that is a command named S=...
        self.refused_unresolvable(f'S\\={OK}; echo hi > $S/x')
        self.refused_unresolvable(f'"S={OK}"; echo hi > $S/x')

    def test_lexer_cannot_make_a_quoted_name_look_like_an_assignment(self):
        # lex() drops quote marks, so these READ as `S=/ok`; bash runs a command
        # named `S=/ok`, S stays unset and `$S/x` is `/x`
        for assign in (f"'S'={OK}", f'"S"={OK}', f"S'='{OK}", f'"S={OK}"', f"'S={OK}'",
                       f"\\S={OK}", f"S\\={OK}", f"export 'S'={OK}", f'export "S"={OK}'):
            with self.subTest(assign=assign):
                self.refused_unresolvable(f"{assign}; echo hi > $S/x")
                self.refused_unresolvable(f"{assign}; echo hi > $S/etc/passwd", )

    def test_lexer_cannot_make_a_quoted_use_look_like_a_variable(self):
        # `$'S'` is the string S, `$S''x` is $S followed by x (lex reads `$Sx`)
        self.refused_unresolvable(f"S={OK}; echo hi > $'S'/x")
        self.refused_unresolvable(f'S={OK}; echo hi > $"S"/x')
        self.refused_unresolvable(f"Sx={OK}; S={OUT}; echo hi > $S''x/f")
        self.refused_unresolvable(f'Sx={OK}; S={OUT}; echo hi > $S""x/f')
        self.refused_unresolvable(f"Sx={OK}; S={OUT}; echo hi > ${{S}}''x/f")
        self.refused_unresolvable(f"S={OK}; echo hi > $\\S/x")

    def test_comment_or_heredoc_text_cannot_stand_in_for_a_clean_assignment(self):
        self.refused_unresolvable(f"'S'={OK} # S={OK}\necho hi > $S/x")
        self.refused_unresolvable(f"'S'={OK}\ncat <<'EOF' > /dev/null\nS={OK}\nEOF\necho hi > $S/x")

    def test_tilde_before_variable(self):
        # bash tilde-expands before parameter expansion: `~$S/x` is a literal `~...`
        self.refused_unresolvable("S=/.claude; echo hi > ~$S/x")
        self.refused_unresolvable(f"S={OK}; mkdir -p ~$S/x")

    def test_special_shell_variable_names(self):
        # RANDOM/SECONDS are dynamic; HOME/PWD/PATH steer other expansions
        for name in ("RANDOM", "SECONDS", "LINENO", "PWD", "OLDPWD", "PATH", "BASH_X"):
            with self.subTest(name=name):
                self.refused_unresolvable(f"{name}={OK}; echo hi > ${name}/x")
        # HOME keeps its pre-existing meaning ($HOME of the hook), never the assigned value
        self.blocked(f"HOME={OK}; echo hi > $HOME/x", "write_outside_containment_root")
        self.blocked(f"HOME={OUT}; echo hi > $HOME/x")

    def test_ifs_resplits_unquoted_expansions(self):
        self.refused_unresolvable(f"IFS=/; S={OK}; cp a $S/x")
        self.refused_unresolvable(f"S={OK}; IFS=/; cp a $S/x")
        self.refused_unresolvable(f"S={OK}; IFS=/ cp a $S/x")

    def test_assignment_left_of_command_is_not_a_definition(self):
        self.refused_unresolvable(f"S={OK} env | tee $S/x")
        self.refused_unresolvable(f"S={OK} bash -c true; echo hi > $S/x")

    def test_inner_scopes_never_resolve(self):
        # the outer shell expands (or does not export) $S for these; the guard cannot say which
        self.refused_unresolvable(f'S={OK}; sh -c "echo hi > $S/x"')
        self.refused_unresolvable(f"S={OK}; sh -c 'echo hi > $S/x'")
        self.refused_unresolvable(f"S={OK}; bash <<'EOF'\necho hi > $S/x\nEOF\n")
        self.refused_unresolvable(f"S={OK}; echo $(echo hi > $S/x)")
        self.refused_unresolvable(f"S={OK}; (echo hi > $S/x)")
        self.refused_unresolvable(f"S={OK}; find . -exec cp {{}} $S/ ';'")
        self.refused_unresolvable(f"S={OK}; find $S -delete")

    def test_inner_scope_own_assignment_is_not_resolved_either(self):
        self.refused_unresolvable(f"sh -c 'S={OK}; echo hi > $S/x'")
        self.refused_unresolvable(f"(S={OK}; echo hi > $S/x)")
        self.refused_unresolvable(f"echo $(S={OK}; echo hi > $S/x)")

    def test_unresolved_cd_still_poisons_relative_targets(self):
        self.refused_unresolvable(f"S={OK}; cd $S && touch f")

    def test_value_substitution_does_not_reach_write_edit_surface(self):
        v = fs.check_path("$S/x", cwd="/workspace")
        self.assertEqual(v.get("code"), "unresolvable_target")

    def test_trap_or_alias_text_that_assigns(self):
        self.refused_unresolvable(f"S={OK}; trap 'S={OUT}' DEBUG; echo hi > $S/x")
        self.refused_unresolvable(f"S={OK}; alias a='S={OUT}'; echo hi > $S/x")

    def test_unset(self):
        self.refused_unresolvable(f"S={OK}; unset S; echo hi > $S/x")

    def test_prose_mentioning_the_name_does_not_authorise_a_second_binding(self):
        # a quoted mention is conservative: it only ever REMOVES resolution
        self.refused_unresolvable(f"S={OK}; echo 'S={OUT}'; echo hi > $S/x")


class TestSuiteStaysFailClosed(Base):
    """The change must not have widened anything that is not a variable target."""

    def test_no_variable_at_all_is_byte_for_byte_the_old_path(self):
        for cmd in ("echo hi > /etc/x", "mkdir /mnt/bigdisk/x", "cp a /opt/b",
                    "sudo -n mkdir -p /mnt/bigdisk"):
            with self.subTest(cmd=cmd):
                self.blocked(cmd, "write_outside_containment_root")

    def test_ack_env_is_not_consulted_by_the_resolver(self):
        # the only bypass is the hook-environment ack, never a command-text one
        self.blocked(f"EPYC_FS_ACK='operator: x 2026-12-01: y' S={OUT}; echo hi > $S/x")


if __name__ == "__main__":
    unittest.main()
