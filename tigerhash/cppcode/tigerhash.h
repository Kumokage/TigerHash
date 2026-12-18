//
// This file is a part of tigerhash project.
// Created by Alex Glushko on 11.07.2021.
//

#ifndef TIGERHASH_TIGERHASH_H
#define TIGERHASH_TIGERHASH_H

#include <algorithm>
#include <cstddef>
#include <cstdint>
#include <cstring>
#include <string>
#include "sboxes.h"

namespace tiger {
    using word64 = std::uint64_t;

    enum class Variant : unsigned char { Tiger = 0x01, Tiger2 = 0x80 };

    class Context {
        word64 state[3] = {0x0123456789ABCDEF, 0xFEDCBA9876543210, 0xF096A5B4C3B2E187};
        word64 total_bytes = 0;
        unsigned char buffer[64] = {};

        static void store_le(unsigned char* dst, word64 value) {
            for (unsigned i = 0; i < 8; ++i) {
                dst[i] = static_cast<unsigned char>(value >> (8 * i));
            }
        }

        static void round(word64& a, word64& b, word64& c, word64 x, unsigned mul) {
            const auto& box = sboxes::tables();
            c ^= x;
            a -= box.t1[c & 0xff] ^ box.t2[(c >> 16) & 0xff] ^
                 box.t3[(c >> 32) & 0xff] ^ box.t4[(c >> 48) & 0xff];
            b += box.t4[(c >> 8) & 0xff] ^ box.t3[(c >> 24) & 0xff] ^
                 box.t2[(c >> 40) & 0xff] ^ box.t1[c >> 56];
            b *= mul;
        }

        static void pass(word64& a, word64& b, word64& c, const word64 x[8], unsigned mul) {
            round(a, b, c, x[0], mul);
            round(b, c, a, x[1], mul);
            round(c, a, b, x[2], mul);
            round(a, b, c, x[3], mul);
            round(b, c, a, x[4], mul);
            round(c, a, b, x[5], mul);
            round(a, b, c, x[6], mul);
            round(b, c, a, x[7], mul);
        }

        static void key_schedule(word64 x[8]) {
            x[0] -= x[7] ^ 0xA5A5A5A5A5A5A5A5;
            x[1] ^= x[0];
            x[2] += x[1];
            x[3] -= x[2] ^ ((~x[1]) << 19);
            x[4] ^= x[3];
            x[5] += x[4];
            x[6] -= x[5] ^ ((~x[4]) >> 23);
            x[7] ^= x[6];
            x[0] += x[7];
            x[1] -= x[0] ^ ((~x[7]) << 19);
            x[2] ^= x[1];
            x[3] += x[2];
            x[4] -= x[3] ^ ((~x[2]) >> 23);
            x[5] ^= x[4];
            x[6] += x[5];
            x[7] -= x[6] ^ 0x0123456789ABCDEF;
        }

        void compress(const unsigned char* block) {
            word64 x[8] = {};
            for (unsigned i = 0; i < 8; ++i) {
                for (unsigned j = 0; j < 8; ++j) {
                    x[i] |= word64(block[8 * i + j]) << (8 * j);
                }
            }
            word64 a = state[0], b = state[1], c = state[2];
            pass(a, b, c, x, 5);
            key_schedule(x);
            pass(c, a, b, x, 7);
            key_schedule(x);
            pass(b, c, a, x, 9);
            state[0] ^= a;
            state[1] = b - state[1];
            state[2] += c;
        }

    public:
        void update(const unsigned char* data, std::size_t length) {
            if (length == 0) return;
            const std::size_t used = total_bytes % sizeof(buffer);
            total_bytes += length;
            if (used != 0) {
                const std::size_t take = (std::min)(length, sizeof(buffer) - used);
                std::memcpy(buffer + used, data, take);
                if (used + take < sizeof(buffer)) return;
                compress(buffer);
                data += take;
                length -= take;
            }
            while (length >= sizeof(buffer)) {
                compress(data);
                data += sizeof(buffer);
                length -= sizeof(buffer);
            }
            std::memcpy(buffer, data, length);
        }

        std::string digest(Variant variant = Variant::Tiger) const {
            Context final = *this;
            // Only the first padding byte differs between Tiger and Tiger2.
            unsigned char padding[72] = {static_cast<unsigned char>(variant)};
            const std::size_t used = total_bytes % sizeof(buffer);
            const std::size_t length_offset = (used < 56 ? 56 : 120) - used;
            store_le(padding + length_offset, total_bytes * 8);
            final.update(padding, length_offset + 8);

            unsigned char result[24];
            for (unsigned i = 0; i < 3; ++i) {
                store_le(result + 8 * i, final.state[i]);
            }
            return std::string(reinterpret_cast<const char*>(result), sizeof(result));
        }
    };

    inline std::string hash(std::string value) {
        Context context;
        context.update(reinterpret_cast<const unsigned char*>(value.data()), value.size());
        const char digits[] = "0123456789abcdef";
        std::string hex;
        for (unsigned char byte : context.digest()) {
            hex += digits[byte >> 4];
            hex += digits[byte & 0xf];
        }
        return hex;
    }
}

#endif // TIGERHASH_TIGERHASH_H
