function [x1, x2] = input_frames(n_frames)
%INPUT_FRAMES Type I and Type II input frames, one frame in each row.
c = project_constants();
count = 2 * n_frames * c.frame;
u = zeros(count, 1);
state = c.seed;
for i = 1:count
    state = mod(48271 * state, 2147483647);
    u(i) = floor(state / 32768) - 32768;
end
x1 = reshape(u(1:2:end) + 1j * u(2:2:end), c.frame, n_frames).';

n = (0:n_frames * c.frame - 1).';
tones = [1344 0.06; 864 0.18; 8543 0.38; -43 0.8];
xi = zeros(size(n));
xq = zeros(size(n));
for t = 1:size(tones, 1)
    xi = xi + tones(t, 1) * cos(tones(t, 2) * pi * n);
    xq = xq + tones(t, 1) * sin(tones(t, 2) * pi * n);
end
x2 = reshape(round(xi) + 1j * round(xq), c.frame, n_frames).';
end
