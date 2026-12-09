# Dataset acquisition

Download the authors' files via the [MinMaxCache repository](https://github.com/athenarc/MinMaxCache#datasets). In the SharePoint folder, use `real/manufacturing.csv` (400,000 rows; 24 MB displayed) and `real_exp/manufacturing.csv` (20,000,000 rows; 1,258,302,573 bytes). Also retain `real/expand_data.ipynb` for reference. The CSV header is `datetime,1,2,3,4,5,6,7`.

Keep the datasets outside this repository, in sibling `datasets/real/` and `datasets/real_exp/` directories. Raw data are not redistributed here; consult the authors' terms before redistribution. SQL scripts select column 2 and map it to the database label `2` (Java internal index 0). SHA-256 checksums must be generated from the actual downloaded files; see the main README. The expansion notebook has not yet been inspected to establish the exact expansion procedure.
