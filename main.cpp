#include <array>
#include <iomanip>
#include <iostream>
#include <stdexcept>
#include <string>

namespace {
constexpr std::array<double, 7> kWeights{{0.25, 0.20, 0.15, 0.10, 0.10, 0.10, 0.10}};
constexpr std::array<const char*, 7> kLabels{{
    "Urgency", "Service gap", "Equity impact", "Implementation feasibility",
    "Climate and disaster resilience", "Long-term sustainability", "Community inclusion"
}};

void print_help() {
    std::cout << "RIPE priority scoring utility v1.0.0\n"
              << "Usage:\n"
              << "  ripe-score --help\n"
              << "  ripe-score --version\n"
              << "  ripe-score --score <urgency> <service-gap> <equity> <feasibility> <resilience> <sustainability> <inclusion>\n"
              << "Each criterion must be an integer from 1 (low) to 5 (high).\n";
}

int parse_rating(const char* raw, const char* label) {
    std::size_t consumed = 0;
    int value = 0;
    try {
        value = std::stoi(raw, &consumed);
    } catch (const std::exception&) {
        throw std::invalid_argument(std::string(label) + " must be an integer from 1 to 5.");
    }
    if (consumed != std::string(raw).size() || value < 1 || value > 5) {
        throw std::invalid_argument(std::string(label) + " must be an integer from 1 to 5.");
    }
    return value;
}
}  // namespace

int main(int argc, char* argv[]) {
    if (argc == 2 && std::string(argv[1]) == "--help") {
        print_help();
        return 0;
    }
    if (argc == 2 && std::string(argv[1]) == "--version") {
        std::cout << "1.0.0\n";
        return 0;
    }
    if (argc != 9 || std::string(argv[1]) != "--score") {
        print_help();
        return argc == 1 ? 0 : 2;
    }

    try {
        double score = 0.0;
        for (std::size_t index = 0; index < kWeights.size(); ++index) {
            const int rating = parse_rating(argv[index + 2], kLabels[index]);
            const double points = (static_cast<double>(rating) / 5.0) * kWeights[index] * 100.0;
            score += points;
            std::cout << kLabels[index] << ": " << rating << "/5 contributes "
                      << std::fixed << std::setprecision(2) << points << " points\n";
        }
        std::cout << "Priority score: " << std::fixed << std::setprecision(1) << score << "/100\n";
        return 0;
    } catch (const std::invalid_argument& error) {
        std::cerr << "Input error: " << error.what() << '\n';
        return 2;
    }
}
