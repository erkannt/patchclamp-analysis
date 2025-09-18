function [fitresult, data,gof] = SpikeANA( file ,Rdesired)
%Function to analyse Icap data in abf format
%   file: structure with filenames


data=abfload(file);
data=data(:,1);
current=data(:,1);
%substract baseline
baseline=mean(data(1:100));
data=data-baseline;
%Exclude stuff
[~,lb]=min(data);
rb=1000;

%look for best fit
gof.rsquare=0;

while gof.rsquare<Rdesired
    rb=rb-10;
    exclude=[[1:lb-1],[rb:length(data)]];

    [fitresult,gof]=expfitExclude(data,exclude,lb);

end
% Plot fit with data.

plot(data);hold on;plot(fitresult,'fit');axis([0 length(data) min(data) max(data)]);hold off;
imagename=[file,'.png'];
print('-dpng ','-r300',imagename);
close(gcf)
end


