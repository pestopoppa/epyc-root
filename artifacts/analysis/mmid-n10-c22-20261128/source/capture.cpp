#include "arg.h"
#include "common.h"
#include "llama.h"

#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <iterator>
#include <stdexcept>
#include <string>
#include <vector>

namespace {
constexpr uint32_t context = 512;
constexpr uint32_t sequences = 4;
constexpr uint32_t batch_size = context * sequences;
constexpr uint32_t first = context / 2;
constexpr uint32_t positions = context - first - 1;
constexpr std::array<char, 8> magic{'N', '1', '0', 'L', 'O', 'G', '1', '\0'};
static_assert(sizeof(llama_token) == 4 && sizeof(float) == 4);

void require(bool ok, const char * message) {
    if (!ok) {
        throw std::runtime_error(message);
    }
}

std::vector<llama_token> tokenize(const llama_vocab * vocab, const std::string & text) {
    std::vector<llama_token> tokens(text.size() + 32);
    const int count = llama_tokenize(vocab, text.data(), text.size(), tokens.data(), tokens.size(), true, true);
    require(count >= 0, "tokenizer returned an error");
    tokens.resize(count);
    return tokens;
}

int tokenize_articles(int argc, char ** argv) {
    require(argc >= 4, "tokenize requires a GGUF followed by article paths");
    auto params = llama_model_default_params();
    params.vocab_only = true;
    params.n_gpu_layers = 0;
    llama_model * model = llama_model_load_from_file(argv[2], params);
    require(model != nullptr, "vocabulary load failed");
    const llama_vocab * vocab = llama_model_get_vocab(model);
    for (int i = 3; i < argc; ++i) {
        std::ifstream input(argv[i], std::ios::binary);
        require(input.is_open(), "article could not be opened");
        const std::string text{std::istreambuf_iterator<char>{input}, {}};
        const auto tokens = tokenize(vocab, text);
        const size_t count = std::min(tokens.size(), static_cast<size_t>(context));
        for (size_t j = 0; j < count; ++j) {
            std::cout << (j ? "," : "") << tokens[j];
        }
        std::cout << '\n';
    }
    llama_model_free(model);
    return 0;
}

int capture(int argc, char ** argv) {
    require(argc > 4, "capture requires token input, output path, and perplexity model args");
    const char * input_path = argv[2];
    const char * output_path = argv[3];
    common_params params;
    params.n_ctx = context;
    params.escape = false;
    require(common_params_parse(argc - 3, argv + 3, params, LLAMA_EXAMPLE_PERPLEXITY), "model args refused");
    require(params.n_ctx == context && params.n_batch == batch_size && params.n_ubatch == context,
            "unexpected batch or context geometry");
    params.n_ctx = batch_size;
    params.n_parallel = sequences;
    llama_numa_init(params.numa);
    auto instance = common_init_from_params(params);
    auto * model = instance->model();
    auto * ctx = instance->context();
    require(model != nullptr && ctx != nullptr, "model or context initialization failed");
    const llama_vocab * vocab = llama_model_get_vocab(model);
    require(!llama_vocab_get_add_eos(vocab), "tokenizer adds EOS");
    const uint32_t vocabulary = llama_vocab_n_tokens(vocab);
    require(vocabulary > 0, "empty vocabulary");

    std::ifstream input(input_path, std::ios::binary | std::ios::ate);
    require(input.is_open() && input.tellg() > 0, "empty token input");
    require(input.tellg() % (sizeof(llama_token) * batch_size) == 0, "token input must be a multiple of 4 sequences");
    std::vector<llama_token> tokens(static_cast<size_t>(input.tellg()) / sizeof(llama_token));
    input.seekg(0);
    input.read(reinterpret_cast<char *>(tokens.data()), tokens.size() * sizeof(llama_token));
    require(input.good(), "token input read failed");
    for (const auto token : tokens) {
        require(token >= 0 && static_cast<uint32_t>(token) < vocabulary, "token out of vocabulary range");
    }

    std::ofstream output(output_path, std::ios::binary);
    require(output.is_open(), "logits output could not be opened");
    output.write(magic.data(), magic.size());
    const std::array<uint32_t, 4> shape{context, positions, vocabulary, static_cast<uint32_t>(tokens.size() / context)};
    output.write(reinterpret_cast<const char *>(shape.data()), sizeof(shape));
    output.write(reinterpret_cast<const char *>(tokens.data()), tokens.size() * sizeof(llama_token));

    llama_batch batch = llama_batch_init(batch_size, 0, 1);
    for (size_t offset = 0; offset < tokens.size(); offset += batch_size) {
        llama_memory_clear(llama_get_memory(ctx), true);
        batch.n_tokens = batch_size;
        for (uint32_t i = 0; i < batch_size; ++i) {
            batch.token[i] = tokens[offset + i];
            batch.pos[i] = i % context;
            batch.n_seq_id[i] = 1;
            batch.seq_id[i][0] = i / context;
            // Preserve perplexity's output count (including the unscored last position).
            batch.logits[i] = batch.pos[i] >= static_cast<llama_pos>(first);
        }
        require(llama_decode(ctx, batch) == 0, "teacher-forced decode failed");
        for (uint32_t seq = 0; seq < sequences; ++seq) {
            const float * logits = llama_get_logits_ith(ctx, seq * context + first);
            require(logits != nullptr, "missing teacher-forced logits");
            for (uint32_t pos = 1; pos < positions; ++pos) {
                const float * row = llama_get_logits_ith(ctx, seq * context + first + pos);
                require(row == logits + static_cast<size_t>(pos) * vocabulary, "non-contiguous score rows");
            }
            output.write(reinterpret_cast<const char *>(logits), positions * vocabulary * sizeof(float));
        }
        require(output.good(), "logit payload write failed");
        std::cerr << "CAPTURED " << (offset + batch_size) / context << '/' << shape[3] << " sequences\n";
    }
    llama_batch_free(batch);
    output.close();
    require(output.good(), "logit capture did not close cleanly");
    return 0;
}
} // namespace

int main(int argc, char ** argv) {
    try {
        require(argc > 1, "mode must be tokenize or capture");
        const std::string mode = argv[1];
        require(mode == "tokenize" || mode == "capture", "unknown mode");
        common_init();
        llama_backend_init();
        const int result = mode == "tokenize" ? tokenize_articles(argc, argv) : capture(argc, argv);
        llama_backend_free();
        return result;
    } catch (const std::exception & error) {
        std::cerr << "FAIL: " << error.what() << '\n';
        return 2;
    }
}
