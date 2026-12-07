function ops = scrambler_ops()
%SCRAMBLER_OPS Real operations for one frame in the scrambler or the descrambler.
c = project_constants();
samples = sum(c.band_length);
ops.mask_multiplications = 2 * samples;
ops.map_multiplications = 2 * samples;
ops.map_subtractions = 2 * samples;
ops.xor = samples * (numel(c.pn1_taps) - 1 + numel(c.pn2_taps) - 1);
ops.key_additions = numel(c.band_length);
ops.additions = ops.map_subtractions + ops.xor + ops.key_additions;
ops.multiplications = ops.mask_multiplications + ops.map_multiplications;
end
