function mse = frame_mse(x, y)
%FRAME_MSE Project MSE of each frame, one frame in each row.
power = max(abs(x).^2, 1);
mse = sqrt(sum(abs(x - y).^2 ./ power, 2)) / size(x, 2);
end
