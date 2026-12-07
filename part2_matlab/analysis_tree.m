function v = analysis_tree(x)
%ANALYSIS_TREE Part I analysis bank (TX): three polyphase stages and the delay balance.
c = project_constants();
[a1, v3] = analysis_stage(x, c);
[a2, v2] = analysis_stage(a1, c);
[v0, v1] = analysis_stage(a2, c);
v = {v0, v1, delay(v2, c.delay_v2), delay(v3, c.delay_v3)};
end

function [low, high] = analysis_stage(x, c)
% H(z) and H(-z), each followed by a decimator.
p = filter(c.e0, 1, x(1:2:end));
q = c.center * delay(x(2:2:end), 8);
low = c.scale * (p + q);
high = c.scale * (p - q);
end

function y = delay(x, d)
y = [zeros(d, 1); x(1:end - d)];
end
