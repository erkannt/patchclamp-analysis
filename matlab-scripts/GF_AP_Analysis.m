% Close all figures and clear workspace
close all;
clear all;

% Select the folder containing ABF files
folder = uigetdir('Select folder containing ABF files');
cd(folder);

% Load all ABF files in the folder
files = dir('*.abf');

% Initialize cell arrays to store event information
event_info = cell(length(files), 3);

% Loop through each ABF file
for file_idx = 1:length(files)
    % Load the ABF file
    [data, si] = abfload2(files(file_idx).name);

    % Extract voltage data
    voltage = data(:, 1, :);

    % Determine the sampling interval in seconds
    sampling_interval = si * 1e-6; % Convert from microseconds to seconds

    % Define threshold for spike detection
    threshold = -10; % Threshold for spike detection (in mV)

    % Define minimum time interval between events (in seconds)
    min_time_interval = 0.02;

    % Initialize variable to store the index of the last detected event
    last_event_index = [];



    % Detect spike events
    spike_indices = find(voltage > threshold);
    if ~isempty(spike_indices)
        spike_events = [spike_indices(1)]; % Initialize with the first spike index
        for i = 2:length(spike_indices)
            if spike_indices(i) - spike_indices(i-1) > 1 % Start of a new event
                spike_events = [spike_events, spike_indices(i)];
            end
        end
    else
        spike_events = []; % If no spikes are detected, initialize spike_events as empty
    end

    % Count the number of spike events
    num_events = length(spike_events);

    % Calculate event frequency (Hz)
    event_frequency = num_events / (length(voltage) * sampling_interval);

    % Store event information in cell array
    event_info{file_idx, 1} = files(file_idx).name; % Filename
    event_info{file_idx, 2} = num_events; % Number of events
    event_info{file_idx, 3} = event_frequency; % Event frequency (Hz)

    % Create a single figure containing subplots for each event
    if ~isempty(spike_indices)
        figure;
        num_events = length(spike_events);
        num_rows = ceil(sqrt(num_events)); % Number of rows of subplots
        num_cols = ceil(num_events / num_rows); % Number of columns of subplots
        for i = 1:num_events
            subplot(num_rows, num_cols, i);
            event_start = max(1, spike_events(i) - 500); % Adjust the window size as needed
            event_end = min(length(voltage), spike_events(i) + 500); % Adjust the window size as needed
            plot(voltage(event_start:event_end));
            title(['Event ', num2str(i)]);
        end
        sgtitle(['Detected Events for File ', num2str(file_idx)]); % Title for the entire figure
    end

    % Output event count and frequency to console
    disp(['File ', num2str(file_idx), ': Number of events detected = ', num2str(num_events)]);
    disp(['File ', num2str(file_idx), ': Event frequency = ', num2str(event_frequency), ' Hz']);
end

% Write event information to an Excel file
xlswrite('event_info.xlsx', event_info, 'Sheet1');
