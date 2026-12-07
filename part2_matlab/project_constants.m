function c = project_constants()
%PROJECT_CONSTANTS Constants of the project.
c.frame = 1024;
c.n_frames = 1000;
c.seed = 630;
c.h = [-1 0 3 0 -8 0 21 0 -45 0 91 0 -191 0 643 1024 ...
       643 0 -191 0 91 0 -45 0 21 0 -8 0 3 0 -1];
c.e0 = c.h(1:2:end);
c.center = c.h(16);
c.scale = 2^(-10.5);
c.rx_scale = 2 .^ [-1.5 -1.5 -1 -0.5];
c.delay_v2 = 30;
c.delay_v3 = 90;
c.system_delay = 210;
c.band_length = [128 128 256 512];
c.group_id = hex2dec('2B');
c.lfsr_bits = 26;
c.pn1_taps = [25 3 0];
c.pn2_taps = [25 3 2 1 0];
end
