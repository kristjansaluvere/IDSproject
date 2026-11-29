# IDSproject

__Project files__  

`Regional_analysis.py` - Compares three hotspot selection methods using 2024 and 2025 collision data and writes the national and regional results to CSV files.  
`regional_map.py` - Reads the results and creates the national comparison chart (plot_national()) and the regional map and chart (plot_regions()).  
`dft-road-casualty-statistics-collision-2024.csv` - Contains the 2024 collision records used to select potential hotspots.  
`dft-road-casualty-statistics-collision-2025.csv` - Contains the 2025 collision records used to evaluate how many serious or fatal collisions occurred in the selected areas.  
`lookup.csv` - Maps local authority codes to the regions used in the analysis.  
`regions.geojson` - Contains the region boundaries used to draw the map of Great Britain.  
`national_results.csv` - Contains national coverage for all three methods and the range from the random baseline simulations.  
`regional_results.csv` - Contains the number of selected cells and the coverage of each method in each region.  




# 1  
1. Jagame ala 1 × 1 km ruutudeks. Kasutame tabelis olevaid meetrites koordinaate location_easting_osgr ja location_northing_osgr.
2. Võrdlusmeetod valib 100 ruutu, kus jaanuarist septembrini registreeriti kõige rohkem õnnetusi.
3. Teine meetod arvestab ruudu enda õnnetuste arvu ja lisab sellele kaheksa naaberruudu keskmise õnnetuste arvu. Seejärel valib ka see meetod 100 kõrgeima tulemusega ruutu. Nii saab katsetada, kas naaberpiirkondade info aitab leida püsivamaid koondumiskohti.
4. Hindame mõlemat meetodit sama mõõdikuga. Arvutame, mitu protsenti oktoobri–detsembri teadaoleva asukohaga õnnetustest toimus kummagi meetodi valitud ruutudes. Mõlemad meetodid katavad 100 km². Ruutude suuruse ja arvu fikseerime enne testperioodi tulemuste vaatamist.  
Lõpptulemuseks teeme kaardi ja väikese võrdlustabeli. Kaart näitab, millised piirkonnad meetodid välja valisid. Tabel näitab, kui palju hilisemaid õnnetusi kumbki meetod kattis.

# 2  
Mida uurime?  
Mida uurime?	Kuidas vastame?
Kuidas erineb õnnetuste kellaajaline jaotus auto ja elektritõukeratta osaluse järgi?  

Kuidas vastame?  
Moodustame joonise tegemisel kolm rühma: auto ilma elektritõukerattata, elektritõukeratas ilma autota ning mõlemad. Näitame iga rühma õnnetuste osakaalu tundide kaupa ja lisame rühmade suurused. Samas võrdluses saame näidata, kui suur osa iga rühma õnnetustest oli jalakäijast kannatanuga.  

Mida uurime?  
Kuidas erineb registreeritud õnnetuste raskusastmete jaotus ilmastikuolude lõikes?  

Kuidas vastame?  
Uuendame HW7 soojuskaarti puhastatud weather veeru põhjal. Näitame iga ilmakategooria juures õnnetuste arvu ning kergete, raskete ja surmaga lõppenud õnnetuste osakaalu.  
