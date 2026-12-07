function y = synthesis_tree(v, sigma)
%SYNTHESIS_TREE Part I synthesis bank (RX) with F0(z) = H0(z) and F1(z) = sigma * H1(z).
% The scale of all stages is at the sub-band inputs.
c = project_constants();
a2 = synthesis_stage(c.rx_scale(1) * v{1}, c.rx_scale(2) * v{2}, sigma, c);
a1 = synthesis_stage(a2, c.rx_scale(3) * v{3}, sigma, c);
y = synthesis_stage(a1, c.rx_scale(4) * v{4}, sigma, c);
end

function y = synthesis_stage(low, high, sigma, c)
% Expanders, F0(z) = H(z), and F1(z) = sigma * H(-z), with integer taps and no scale.
y = zeros(2 * numel(low), 1);
y(1:2:end) = filter(c.e0, 1, low + sigma * high) / c.center;
y(2:2:end) = delay(low - sigma * high, 7);
end

function y = delay(x, d)
y = [zeros(d, 1); x(1:end - d)];
end
