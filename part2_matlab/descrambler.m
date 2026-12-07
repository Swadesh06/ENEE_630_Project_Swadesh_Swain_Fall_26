function v = descrambler(vs, frames)
%DESCRAMBLER RX descrambling of V0 to V3. Cell k holds sub-band k - 1, one frame in each row.
v = cell(size(vs));
for k = 0:3
    [pn_i, pn_q] = pn_masks(frames, k);
    v{k + 1} = real(vs{k + 1}) .* pn_i + 1j * imag(vs{k + 1}) .* pn_q;
end
end
