%% Captrans analysis, combined by Bobby


%%%%%%%%% Parameters %%%%%%%%%%%%

Vpulse = -5;  % Voltage pulse size in mV

fitWindowStart = 3.34;   % Adjust to the peak of the captrans, ms
fitWindowEnd = 5;     % Adjust this to desired end of fit, about 1ms for neurones, ms

interpolationTime = 3.18; % Adjust to start of voltage pulse, ms

steadyStateStart = 15;  %start of steady state in ms
steadyStateEnd = 45;    %end of steady state in ms


%%%%%%%%% Select all captrans files %%%%%%%

folderPath = '../output/capacitance-after-abf-files';
fileList = dir(folderPath);
filePaths = fullfile({fileList.folder}, {fileList.name});


%%%% Loop through each file and perform analysis %%%

allResults = [];

% Define the header for the CSV file
header = {'Filename', 'RecordedSeriesR', 'RecordedMembraneR', 'RecordedMembraneC', ...
    'InterpolatedSeriesR', 'InterpolatedMembraneR', 'InterpolatedMembraneC', ...
    'InputR', 'Tau'};

for file = fileList'
    if ~endsWith(file.name, '.abf')
        continue;
    end
    fullFilePathAsCellArray = fullfile({file.folder}, {file.name});
    fullFilePath = fullFilePathAsCellArray{1};

    [a,b,h] = abfload(fullFilePath);

    mul = 20 / b;  % Multiplicator for correcting the sampling rate
    I = a(:,1);
    t = (cumsum(ones(size(a, 1), 1)) - 1) * b / 1000;  % Creates an array of time points in ms
    I = I - mean(I(1:mul * 20));  % Subtracts baseline current so your current pulse starts from 0pA

    %short code to find the real peak location and set it. Then set new
    %interpolation time to be multiple of two?
    [Imin, IdxImin] = min(I(1:2600));
    fitWindowStart = t(IdxImin);
    [peak(1), locs(1)] = findpeaks(-I, 'MINPEAKHEIGHT', 0.9*max(-I), 'NPEAKS', 1); % finds the first peak of on the CapTrans recording


    I = I - mean(I(1:locs(1)-mul*20));                                            % more precise baseline subtraction
    Isteady = mean(I(find(t == steadyStateStart):(find(t == steadyStateEnd))));   % measures steady-state current to calculate Rm+Rs

    % Define the fitting window indices
    lb = find(t >= fitWindowStart, 1);  % Find the index corresponding to the start time
    rb = find(t >= fitWindowEnd, 1);    % Find the index corresponding to the end time

    % Perform the fit within the specified window
    fitType = 'A*exp(-(x-x1)/tau)+C';  % Set a function type which will be fitted to the data
    try
        [xfit, gof1] = fit(t(lb:rb), I(lb:rb), fitType, 'StartPoint', [-peak(1) Isteady 0.5 t(lb)]);
    catch ME
        disp(['ERROR processing file: ', file.name]);
        disp(getReport(ME, 'extended'));
        continue;
    end

    % Interpolate the value for real peak at the specified time point
    interpolatedPeak = xfit.A * exp(-(interpolationTime - xfit.x1) / xfit.tau) + xfit.C;

    % Compute passive membrane properties
    inputR = Vpulse/Isteady*1000;            % input resistance, MOhm
    recordedSeriesR = Vpulse/peak(1)*1000;   % series resistance, MOhm
    interpolatedSeriesR = Vpulse/interpolatedPeak*1000;
    tau = xfit.tau;                         % decay time constant, ms
    recordedMembraneR = inputR-recordedSeriesR;
    interpolatedMembraneR = inputR-interpolatedSeriesR;
    recordedMembraneC = (tau*inputR)/(recordedSeriesR*recordedMembraneR)*1000;   % membrane capacitance, pF
    interpolatedMembraneC = (tau*inputR)/(interpolatedSeriesR*interpolatedMembraneR)*1000;

    figure();
    if b == 20 %sampling interval of 20us, 50kHz
        % make a graph
        plot(t(101:851), I(101:851));  %the region to plot
        hold on
        plot(t((interpolationTime*50)-5:rb+250), xfit.A * exp(-(t((interpolationTime*50)-5:rb+250) - xfit.x1) / xfit.tau) + xfit.C, 'r'); %*50 refers to sampling?
        line([t(interpolationTime*50) t(interpolationTime*50 )],[50 -1.25*peak(1)], 'Color', [0 0 0]);
        line([t(steadyStateStart*50):t(steadyStateEnd*50)], [Isteady * ones(1, steadyStateEnd - steadyStateStart + 1)], 'Color', [0 1 0]);
        axis([min(t(101:451)) max(t(101:451)) 1.5*min(I(101:851)) 1.5*max(I(101:851))]);
    elseif b == 10 %sampling interval of 10us, 100kHz
        plot(t(101:851), I(101:851));  %the region to plot
        hold on
        plot(t((interpolationTime*100)-5:rb+250), xfit.A * exp(-(t((interpolationTime*100)-5:rb+250) - xfit.x1) / xfit.tau) + xfit.C, 'r'); %*50 refers to sampling?
        line([t(interpolationTime*100) t(interpolationTime*100 )],[50 -1.25*peak(1)], 'Color', [0 0 0]);
        line([t(steadyStateStart*100):t(steadyStateEnd*100)], [Isteady * ones(1, steadyStateEnd - steadyStateStart + 1)], 'Color', [0 1 0]);
        axis([min(t(101:451)) max(t(101:451)) 1.5*min(I(101:851)) 1.5*max(I(101:851))]);
    end
    exportImageName = fullFilePath(1:end-4);
    print(exportImageName, '-dpng');
    close;

    % Collect results for this abf file
    results = [{file.name}, recordedSeriesR, recordedMembraneR, recordedMembraneC, interpolatedSeriesR, interpolatedMembraneR, interpolatedMembraneC, inputR, tau];
    allResults = [allResults; results];
end

% Write the collected results to a CSV file
outputFileName = '../output/captrans_after_results.csv';
writecell([header; allResults], outputFileName);

disp(['Results saved to ', outputFileName]);