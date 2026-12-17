"""Classification of every reviewed paper (uploaded corpus) by platform/theme and sensing modality, used for Figure 2 and Table 1.
L = leaf / ground (proximal), U = UAV, S = satellite / airborne, W = weather / forecasting, B = pathogen biology / assessment, M = methods / reviews.
Modalities: H hyperspectral, MS multispectral, T thermal, R RGB/texture, F fluorescence, X structure (LiDAR, height, radar), E weather / IoT."""
PL = {'L': 'Leaf / ground', 'U': 'UAV', 'S': 'Satellite / airborne', 'W': 'Weather / forecasting', 'B': 'Pathogen biology / assessment', 'M': 'Methods / reviews'}
MO = {'H': 'Hyperspectral', 'MS': 'Multispectral', 'T': 'Thermal', 'R': 'RGB / texture', 'F': 'Fluorescence', 'X': 'Structure (LiDAR, height, radar)', 'E': 'Weather / IoT'}
RAW = {
    'Aasen|2018': ('U M', 'H MS'), 'Abdulridha|2019': ('L U', 'H'), 'Abdulridha|2023': ('U', 'H'), 'Albahli|2025': ('U', 'R MS E'), 'Albattah|2022': ('U', 'R'),
    'Aldakheel|2024': ('L', 'R'), 'Alexandridis|2017': ('U', 'MS R'), 'Anderegg|2019': ('L', 'H'), 'Apan|2004': ('S', 'H'), 'Bal|2014': ('B W', 'E'),
    'Baranowski|2015': ('L', 'H T'), 'Bijlwan|2025': ('W', 'E'), 'Blasch|2023': ('U S', 'MS'), 'Bohnenkamp|2019': ('L U', 'H'), 'Bohnenkamp|2021': ('L', 'H'),
    'Calderón|2013': ('S', 'H T F'), 'Calderón|2014': ('U', 'MS T'), 'Chatterjee|2022': ('B', ''), 'Chattopadhyay|2011': ('B W', 'E'), 'Chen|2023': ('L', 'H'),
    'Chou|2000': ('B', 'F'), 'Conn|1990': ('B', ''), 'Cross|2024': ('L', 'H'), 'Dai|2024': ('L M', 'R'), 'Das|2015': ('L S', 'H MS'), 'Das|2020': ('L', 'H'),
    'Deng|2024': ('U', 'R MS'), 'Dev|2019': ('B', ''), 'Elamin|2022': ('U', 'R X'), 'Eljanyani|2026': ('L', 'H'), 'Falcioni|2026': ('L', 'H'), 'Fei|2023': ('U', 'R MS T'),
    'Feng|2020': ('L', 'H'), 'Feng|2021': ('L', 'H T R'), 'Fenu|2021': ('W', 'E'), 'Gleason|2008': ('W', 'E'), 'Gold|2020': ('L', 'H'), 'Gruninger|2004': ('M', 'H'),
    'Guo|2021': ('U', 'H R'), 'He|2025': ('W M', 'E'), 'Huang|2014': ('L', 'H'), 'Huang|2020': ('L', 'H R'), 'Hueni|2017': ('L M', 'H'), 'Jiang|n.d.': ('U S', 'MS'),
    'Karthikeyan|2017': ('S M', 'X'), 'Kokaly|1999': ('L', 'H'), 'Krishna|2014': ('L', 'H'), 'Leinonen|2004': ('L', 'T R'), 'Li|2024': ('M', ''), 'Li|2025': ('U', 'MS R'),
    'Lin|2024': ('L', 'H'), 'Liu|2018': ('L', 'X'), 'Liu|2020': ('U', 'H R'), 'Liu|2024': ('U', 'MS T R'), 'Liu|2026a': ('L U', 'H MS'), 'Liu|2026b': ('L', 'H'),
    'Lu|2025': ('L U', 'H MS E'), 'Lv|2023': ('L', 'H'), 'Ma|2026': ('L', 'H'), 'Mahlein|2013': ('L', 'H'), 'Mahlein|2019': ('L', 'H T F'), 'Maimaitijiang|2017': ('U', 'R MS T'),
    'Maimaitijiang|2020': ('U', 'R MS T X'), 'Mandal|2022': ('L', 'H'), 'Mandal|2023': ('L', 'H'), 'Martínez-Martínez|2018': ('L', 'H'), 'Mehta|2019': ('W M', 'E'),
    'Meng|2020': ('L', 'H'), 'Meyer|2018': ('M', ''), 'Mishra|2009': ('B', ''), 'Moshou|2005': ('L', 'H F'), 'Mustafa|2023': ('L', 'H F R'), 'Nguyen|2021': ('L', 'H'),
    'Nguyen|2023': ('U', 'MS'), 'Nitu|2025': ('S U', 'H'), 'Oerke|2006': ('L', 'T'), 'Ouhami|2021': ('M', 'R E'), 'Pandey|2013': ('B', ''), 'Pantazi|2017': ('L', 'H'),
    'Patil|2022': ('L', 'R E'), 'Poblete|2023': ('S', 'MS H T'), 'Prateeksha|2025': ('M', 'R MS'), 'Ram|2018': ('B', ''), 'Rana|2017': ('B W', 'E'), 'Ren|2026': ('U', 'H T'),
    'Revill|2020': ('U S', 'MS'), 'Rischbeck|2016': ('L', 'H T X'), 'Roberts|2017': ('M', ''), 'Ruan|2022': ('S W', 'MS E'), 'Samadzadegan|2025': ('M', ''),
    'Sanjana Veni|2024': ('B', ''), 'Selvaprakash|2026': ('L', 'H'), 'Shafiee|2021': ('U', 'MS'), 'Shukla|2023': ('L', 'H'), 'Singh|2024': ('W', 'E'), 'Su|2018': ('U', 'MS'),
    'Syeda|2025': ('L', 'R'), 'Terentev|2023': ('L', 'H'), 'Thenkabail|2004': ('L', 'H'), 'Tian|2021': ('L', 'H'), 'Verma|2023': ('B W', 'E'), 'Veys|2019': ('L', 'MS'),
    'Vickers|2001': ('M', ''), 'Wang|2023': ('L', 'R'), 'Wijayanto|2024': ('U', 'MS T R'), 'Xiao|2023': ('U S', 'MS'), 'Xie|2015': ('L', 'H R'), 'Xu|2025': ('L', 'R E'),
    'Yokoya|2017': ('S M', 'H MS'), 'Yu|2021': ('L U', 'H'), 'Yu|2025': ('L', 'H F'), 'Yuan|2022': ('L', 'H'), 'Yuan|2025': ('U S', 'MS'), 'Yue|2019': ('U', 'R'),
    'Zandi|2025': ('M', ''), 'Zarco-Tejada|2018': ('S', 'H T F'), 'Zeng|2017': ('U', 'MS H'), 'Zhang|2012': ('L', 'H'), 'Zhang|2014a': ('S W', 'MS E'), 'Zhang|2019a': ('U', 'T R'),
    'Zhang|2019b': ('U', 'H'), 'Zhang|2020a': ('M', 'H'), 'Zhang|2020b': ('U', 'MS'), 'Zhang|2022': ('L', 'H'), 'Zhang|2024': ('L', 'H'), 'Zhao|2018': ('U', 'H'),
    'Zheng|2018': ('S', 'MS H'), 'Zhu|2017': ('L', 'H R'), 'Zhu|2024': ('U M', 'R MS H'),
    'Bisht|2018': ('B', ''), 'Bhattacharya|2013': ('S W', 'H E'), 'Sachan|2026': ('L', 'R'), 'Cao|2018': ('U L', 'T MS R'), 'Kong|2018': ('L', 'H'),
    'Gumma|2020': ('S', 'MS'), 'Latwal|2019': ('S', 'MS'), 'Neetu|2019': ('S', 'MS'), 'Rao|2021': ('S', 'MS X'),
}
CLASS = {k: ([PL[x] for x in v[0].split()], [MO[x] for x in v[1].split()]) for k, v in RAW.items() if v}
YEAR = {k: (int(k.split('|')[1][:4]) if k.split('|')[1][:4].isdigit() else None) for k in CLASS}
