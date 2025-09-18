

% Select the top folder
topfolder = uigetdir('Select TOP folder ');

% Process all subfolders
T = processSubfolders(topfolder);

% Save the table to a single CSV file in the top folder
writetable(T, fullfile(topfolder, 'gapfree_files.csv'));

function T = processSubfolders(folder)
% Change to the current folder
cd(folder);

% Get a list of all ABF files in the current folder
files = dir('*abf');

% Initialize the table
T = table();



for i=1:length(files)
    %   loading files
    [data,b,h]=abfload2(files(i).name);

    if h.nOperationMode == 3 && strcmp(h.recChUnits{1}, 'mV') %if gap free and units in mV, for other would be pA

        % Create a new table row for the current file
        tempTable = table();
        tempTable.filename = {files(i).name};

        % Append the row to the main table
        T = [T; tempTable];

    end

end



% Process subfolders recursively
subfolders = dir(fullfile(folder, '*.*'));
subfolders = subfolders([subfolders.isdir]);
subfolders = subfolders(~ismember({subfolders.name}, {'.', '..'}));

for i = 1:length(subfolders)
    % Recursively process subfolders and concatenate tables
    subfolderTable = processSubfolders(fullfile(folder, subfolders(i).name));
    T = [T; subfolderTable];
end
end

