"""History and browser contract for the live host telemetry panel."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from unittest.mock import Mock, patch

from dashboard import host_telemetry as telemetry


def test_history_cap_and_independent_gpus():
    with telemetry._LOCK:
        telemetry._HISTORY.clear()
        for i in range(65):
            with patch.object(telemetry, '_cpu_usage', return_value={'util_pct': i}), \
                 patch.object(telemetry, '_mem_usage', return_value={'used_pct': i + 1}), \
                 patch.object(telemetry, '_gpu_usage', return_value=[
                     {'card': 'card2', 'busy_pct': i, 'vram_used_pct': i + 2},
                     {'card': 'card3', 'busy_pct': i + 10, 'vram_used_pct': i + 20},
                 ]), patch.object(telemetry, '_top_processes', return_value=[]), \
                 patch.object(telemetry.time, 'strftime', return_value=str(i)):
                telemetry._sample_locked()
        history = telemetry._history_locked()
        telemetry._HISTORY.clear()
    assert history['max_points'] == 60
    assert history['cadence_s'] == 2.5
    assert history['timestamps'] == [str(i) for i in range(5, 65)]
    assert history['cpu_pct'][0] == 5
    assert history['mem_used_pct'][-1] == 65
    assert history['gpus']['card2']['busy_pct'][-1] == 64
    assert history['gpus']['card3']['busy_pct'][-1] == 74
    assert history['gpus']['card2']['vram_used_pct'][-1] == 66
    assert history['gpus']['card3']['vram_used_pct'][-1] == 84


def test_burst_requests_do_not_resample_cpu():
    with telemetry._LOCK:
        telemetry._HISTORY.clear()
        telemetry._PREV_CPU = None
        telemetry._PREV_CORES.clear()
    stat = 'cpu 10 0 10 80\ncpu0 10 0 10 80\n'
    with patch.object(telemetry, '_read_text', side_effect=lambda path: stat if path == '/proc/stat' else None), \
         patch.object(telemetry, '_gpu_usage', return_value=[]), \
         patch.object(telemetry, '_top_processes', return_value=[]), \
         patch.object(telemetry, '_sampler_loop', return_value=None):
        with telemetry._LOCK:
            telemetry._sample_locked()
            telemetry._SAMPLER = Mock()
            telemetry._SAMPLER.is_alive.return_value = True
        with ThreadPoolExecutor(max_workers=8) as pool:
            results = list(pool.map(lambda _: telemetry.read_host_telemetry(), range(20)))
        assert len(telemetry._HISTORY) == 1
        assert telemetry._PREV_CPU[1:] == (100, 80)
        assert telemetry._PREV_CORES == {0: (100, 80)}
        assert all(r['history']['timestamps'] == results[0]['history']['timestamps'] for r in results)
        assert results[0]['cpu']['util_pct'] is None
    with telemetry._LOCK:
        telemetry._HISTORY.clear()
        telemetry._PREV_CPU = None
        telemetry._PREV_CORES.clear()
        telemetry._SAMPLER = None


def test_machine_history_contract():
    page = (Path(__file__).resolve().parents[1] / 'dashboard/static/machine.html').read_text()
    panel = page.split('<section id="host-btop"', 1)[1].split('</script>', 1)[0]
    for expected in ('d.history', 'hist.gpus[g.card].busy', 'hist.gpus[g.card].vram',
                     'epyc_host_btop_hist_v2', 'localStorage', 'cache: "no-store"',
                     'lastTimestamp', '<circle'):
        assert expected in panel
