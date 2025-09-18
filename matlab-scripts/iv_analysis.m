folderPath = '../output/iv-abf-files';
fileList = dir(folderPath);
filePaths = fullfile({fileList.folder}, {fileList.name});

allResults = [];

% Define the header for the CSV file
header = {'Filename', 'Voltage, mV', 'INa, pA', 'IKa, pA', 'IKdr, pA'};

for file = fileList'
    if ~endsWith(file.name, '.abf')
        continue;
    end
    fullFilePathAsCellArray = fullfile({file.folder}, {file.name});
    fullFilePath = fullFilePathAsCellArray{1};

    %   loading files
    data=abfload(fullFilePath);
    voltage=data(:,2,:);
    current=data(:,3,:);    %assumes three channels

    %get volt stuff
    pulse = voltage(1000,:);

    %get current stuff
    INa=min(current((300: 7000), :));
    IKa=max(current((300: 7000), :));  % could be : : if no artefacts
    IKdr=mean(current((9500: 10200), :));
    figure();
    plot(pulse,IKdr,'DisplayName','IKdr');hold on;plot(pulse,INa,'DisplayName','INa');plot(pulse,IKa,'DisplayName','IKa');
    scatter(pulse,IKdr);scatter(pulse,INa);scatter(pulse,IKa);hold off;
    exportImageName = fullFilePath(1:end-4);
    print(exportImageName, '-dpng');
    close;

    % Collect results for this abf file
    for i = 1:length(pulse)
        results = [{file.name}, pulse(i), INa(i), IKa(i), IKdr(i)];
        allResults = [allResults; results];
    end
end

% Write the collected results to a CSV file
outputFileName = '../output/iv_results.csv';
writecell([header; allResults], outputFileName);

disp(['Results saved to ', outputFileName]);