%RUN_PART2 Part II: scrambler and descrambler with the Part I filters (Table 2).
tic;
here = fileparts(mfilename('fullpath'));
addpath(here);
root = fileparts(here);
results = fullfile(root, 'results', 'part2');
if ~exist(results, 'dir'), mkdir(results); end

c = project_constants();
n_frames = c.n_frames;
sigma = -1;
frames = (0:n_frames).';
[x1, x2] = input_frames(n_frames);
signals = {x1, x2};

mse = zeros(2, 2);
exact = true;
for s = 1:2
    x = signals{s};
    stream = [reshape(x.', [], 1); zeros(c.frame, 1)];
    v = analysis_tree(stream);
    tx = cell(1, 4);
    for k = 1:4
        tx{k} = reshape(v{k}, [], n_frames + 1).';
    end
    rx = descrambler(scrambler(tx, frames), frames);
    w = cell(1, 4);
    for k = 1:4
        w{k} = reshape(rx{k}.', [], 1);
    end
    y_plain = synthesis_tree(v, sigma);
    y_scrambled = synthesis_tree(w, sigma);
    exact = exact && isequal(y_plain, y_scrambled);
    span = c.system_delay + (1:n_frames * c.frame);
    mse(s, 1) = mean(frame_mse(x, reshape(y_plain(span), c.frame, n_frames).'));
    mse(s, 2) = mean(frame_mse(x, reshape(y_scrambled(span), c.frame, n_frames).'));
end
ops = scrambler_ops();

group = @(n) regexprep(sprintf('%d', n), '(\d)(?=(\d{3})+$)', '$1,');
row = @(label, a, b) sprintf('%-28s%12s%17s', label, a, b);
names = {'Type I: random data', 'Type II: band pass'};
status = 'None, bit-exact';
if ~exact, status = 'Yes'; end

lines = {
    'ENEE 630 Project, Part II: data scrambler (MATLAB)'
    sprintf('%d frames, Option 1: F1(z) = -H1(z)', n_frames)
    ''
    sprintf('%-28s%9s%12s%17s', 'Table 2', 'MSE', 'Additions', 'Multiplications')
    sprintf('%-28s%9.5f%12s%17s', names{1}, mse(1, 2), group(ops.additions), group(ops.multiplications))
    sprintf('%-28s%9.5f%12s%17s', names{2}, mse(2, 2), group(ops.additions), group(ops.multiplications))
    ''
    sprintf('%-28s%.5f and %.5f', 'MSE without the scrambler', mse(1, 1), mse(2, 1))
    sprintf('%-28s%s', 'Change in the RX output', status)
    ''
    row('Operations for one frame', 'Additions', 'Multiplications')
    row('Mask Re and Im', '0', group(ops.mask_multiplications))
    row('Map b to 1 - 2b', group(ops.map_subtractions), group(ops.map_multiplications))
    row('PN bits (XOR)', group(ops.xor), '0')
    row('Four keys', group(ops.key_additions), '0')
    row('Total, one side', group(ops.additions), group(ops.multiplications))
    ''
    sprintf('Finished in %.0f s. See results/part2/.', toc)};
fprintf('%s\n', lines{:});

fid = fopen(fullfile(results, 'summary.txt'), 'w');
fprintf(fid, '%s\n', lines{:});
fclose(fid);

fid = fopen(fullfile(results, 'table2.csv'), 'w');
fprintf(fid, 'signal,frames,mse_without_scrambler,mse_with_scrambler,additions,multiplications\n');
fprintf(fid, 'I,%d,%.12f,%.12f,%d,%d\n', n_frames, mse(1, 1), mse(1, 2), ops.additions, ops.multiplications);
fprintf(fid, 'II,%d,%.12f,%.12f,%d,%d\n', n_frames, mse(2, 1), mse(2, 2), ops.additions, ops.multiplications);
fclose(fid);

shown = [0, 1, n_frames - 1];
masks = zeros(0, 5);
for k = 0:3
    [pn_i, pn_q] = pn_masks(shown, k);
    n = c.band_length(k + 1);
    for f = 1:numel(shown)
        masks = [masks; repmat([shown(f), k], n, 1), (0:n - 1).', pn_i(f, :).', pn_q(f, :).']; %#ok<AGROW>
    end
end
fid = fopen(fullfile(results, 'pn_masks.csv'), 'w');
fprintf(fid, 'frame,band,n,pn_i,pn_q\n');
fprintf(fid, '%d,%d,%d,%d,%d\n', masks.');
fclose(fid);
