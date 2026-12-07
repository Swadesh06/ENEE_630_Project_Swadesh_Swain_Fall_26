function [pn_i, pn_q] = pn_masks(frames, k)
%PN_MASKS Masks PN_i,k and PN_q,k (+1 or -1) of sub-band k = 0 to 3, one frame in each row.
c = project_constants();
key = frames(:) * 2^(10 + k) + (2 * k + 1) * c.group_id;
n = c.band_length(k + 1);
pn_i = 1 - 2 * pn_generator(key, c.pn1_taps, n);
pn_q = 1 - 2 * pn_generator(key, c.pn2_taps, n);
end
