function vs = scrambler(v, frames)
%SCRAMBLER TX scrambling of V0 to V3. Cell k holds sub-band k - 1, one frame in each row.
vs = cell(size(v));
for k = 0:3
    [pn_i, pn_q] = pn_masks(frames, k);
    vs{k + 1} = real(v{k + 1}) .* pn_i + 1j * imag(v{k + 1}) .* pn_q;
end
end
