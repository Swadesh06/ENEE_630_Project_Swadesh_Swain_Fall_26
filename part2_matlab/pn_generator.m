function bits = pn_generator(keys, taps, n)
%PN_GENERATOR 26-bit LFSR. Returns n PN bits for each key, one key in each row.
c = project_constants();
modulus = 2^c.lfsr_bits;
state = mod(keys(:), modulus);
bits = zeros(numel(state), n);
for i = 1:n
    bit = zeros(size(state));
    for tap = taps
        bit = bit + mod(floor(state / 2^tap), 2);
    end
    bit = mod(bit, 2);
    bits(:, i) = bit;
    state = mod(2 * state + bit, modulus);
end
end
