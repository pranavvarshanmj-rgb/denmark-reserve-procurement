# -*- coding: utf-8 -*-
"""Writes references.tex (Harvard, author-year natbib) and refs_keys.txt. DOIs are included only where verified."""
R = []
def add(key, label, authors_full, body):
    R.append((key, label, authors_full, body))
def j(auth, yr, title, jour, vol, pages, doi=None, issue=None):
    v = f'{vol}({issue})' if issue else f'{vol}'
    s = f"{auth} ({yr}) ‘{title}’, \\emph{{{jour}}}, {v}, pp. {pages}."
    if doi: s += f" \\doi{{{doi}}}."
    return s

# ---- original 12 (text unchanged from the preprint) ----
add('chen','Chen et~al.(2010)','Chen, Li, Lau, Cao and Wang', "Chen, J., Li, W., Lau, A., Cao, J. and Wang, K. (2010) ‘Automated load curve data cleansing in power systems’, \\emph{IEEE Transactions on Smart Grid}, 1(2), pp. 213--221. \\doi{10.1109/TSG.2010.2053052}.")
add('cho','Cho and Papavasiliou(2024)','Cho and Papavasiliou', "Cho, J. and Papavasiliou, A. (2024) ‘Exact mixed-integer programming approach for chance-constrained multi-area reserve sizing’, \\emph{IEEE Transactions on Power Systems}, 39(2), pp. 3310--3323. \\doi{10.1109/TPWRS.2023.3279692}.")
add('energinet','Energinet(n.d.)','Energinet', "Energinet (n.d.) \\emph{Production and consumption settlement}. Energi Data Service. \\url{https://www.energidataservice.dk/tso-electricity/productionconsumptionsettlement}.")
add('dur','Forsyningstilsynet(2018)','Forsyningstilsynet', "Forsyningstilsynet (2018) \\emph{Energinets indk{\\o}b af reserver i elsystemet}. Danish Utility Regulator, Table 10, p. 65. \\url{https://cdn1.gopublic.dk/forsyningstilsynet/Media/638231418701780061/2018_12_21_rapportfin.pdf}.")
add('kaut','Kaut(2014)','Kaut', "Kaut, M. (2014) ‘A copula-based heuristic for scenario generation’, \\emph{Computational Management Science}, 11(4), pp. 503--516. \\doi{10.1007/s10287-013-0184-4}.")
add('kley','Kleywegt et~al.(2002)','Kleywegt, Shapiro and Homem-de-Mello', "Kleywegt, A.J., Shapiro, A. and Homem-de-Mello, T. (2002) ‘The sample average approximation method for stochastic discrete optimization’, \\emph{SIAM Journal on Optimization}, 12(2), pp. 479--502. \\doi{10.1137/S1052623499363220}.")
add('mauch','Mauch et~al.(2013)','Mauch, Apt, Carvalho and Jaramillo', "Mauch, B., Apt, J., Carvalho, P.M.S. and Jaramillo, P. (2013) ‘What day-ahead reserves are needed in electric grids with high levels of wind power?’, \\emph{Environmental Research Letters}, 8(3), 034013. \\doi{10.1088/1748-9326/8/3/034013}.")
add('opsd','Open Power System Data(2020)','Open Power System Data', "Open Power System Data (2020) \\emph{Data package time series}. Version 2020-10-06. Hourly data and ENTSO-E source files. \\doi{10.25832/time_series/2020-10-06}. \\url{https://data.open-power-system-data.org/time_series/2020-10-06/}.")
add('pap','Papavasiliou et~al.(2022)','Papavasiliou, Bouso, Apelfr{\\"o}jd, Wik, Gueuning and Langer', "Papavasiliou, A., Bouso, A., Apelfr{\\\"o}jd, S., Wik, E., Gueuning, T. and Langer, Y. (2022) ‘Multi-area reserve dimensioning using chance-constrained optimization’, \\emph{IEEE Transactions on Power Systems}, 37(5), pp. 3982--3994. \\doi{10.1109/TPWRS.2021.3133102}.")
add('pin','Pinson et~al.(2007)','Pinson, Chevallier and Kariniotakis', "Pinson, P., Chevallier, C. and Kariniotakis, G.N. (2007) ‘Trading wind generation from short-term probabilistic forecasts of wind power’, \\emph{IEEE Transactions on Power Systems}, 22(3), pp. 1148--1156. \\doi{10.1109/TPWRS.2007.901117}.")
add('politis','Politis and Romano(1992)','Politis and Romano', "Politis, D.N. and Romano, J.P. (1992) ‘A circular block-resampling procedure for stationary data’, in LePage, R. and Billard, L. (eds.) \\emph{Exploring the Limits of Bootstrap}. New York: Wiley, pp. 263--270.")
add('xiong','Xiong et~al.(2026)','Xiong, Fioriti, Neumann, Riepin and Brown', "Xiong, B., Fioriti, D., Neumann, F., Riepin, I. and Brown, T. (2026) \\emph{Prebuilt electricity network for PyPSA-Eur based on OpenStreetMap data}. Version 0.7. Zenodo. \\doi{10.5281/zenodo.18619025}.")

# ---- reserve requirements and wind integration ----
add('papoc','Papavasiliou et~al.(2011)','Papavasiliou, Oren and O’Neill', j("Papavasiliou, A., Oren, S.S. and O’Neill, R.P.",2011,"Reserve requirements for wind power integration: a scenario-based stochastic programming framework","IEEE Transactions on Power Systems",26,"2197--2206","10.1109/TPWRS.2011.2121095",4))
add('papo13','Papavasiliou and Oren(2013)','Papavasiliou and Oren', j("Papavasiliou, A. and Oren, S.S.",2013,"Multiarea stochastic unit commitment for high wind penetration in a transmission constrained network","Operations Research",61,"578--592","10.1287/opre.2013.1174",3))
add('orteg','Ortega-Vazquez and Kirschen(2009)','Ortega-Vazquez and Kirschen', j("Ortega-Vazquez, M.A. and Kirschen, D.S.",2009,"Estimating the spinning reserve requirements in systems with significant wind power generation penetration","IEEE Transactions on Power Systems",24,"114--124",None,1))
add('doh','Doherty and O’Malley(2005)','Doherty and O’Malley', j("Doherty, R. and O’Malley, M.",2005,"A new approach to quantify reserve demand in systems with significant installed wind capacity","IEEE Transactions on Power Systems",20,"587--595",None,2))
add('holt','Holttinen et~al.(2011)','Holttinen, Meibom, Orths, Lange, O’Malley, Tande, Estanqueiro, Gomez, S{\\"o}der, Strbac, Smith and van Hulle', j("Holttinen, H., Meibom, P., Orths, A., Lange, B., O’Malley, M., Tande, J.O., Estanqueiro, A., Gomez, E., S{\\\"o}der, L., Strbac, G., Smith, J.C. and van Hulle, F.",2011,"Impacts of large amounts of wind power on design and operation of power systems, results of IEA collaboration","Wind Energy",14,"179--192",None,2))
add('hirth15','Hirth and Ziegenhagen(2015)','Hirth and Ziegenhagen', j("Hirth, L. and Ziegenhagen, I.",2015,"Balancing power and variable renewables: three links","Renewable and Sustainable Energy Reviews",50,"1035--1051","10.1016/j.rser.2015.04.180"))
# ---- stochastic programming ----
add('birge','Birge and Louveaux(2011)','Birge and Louveaux', "Birge, J.R. and Louveaux, F. (2011) \\emph{Introduction to stochastic programming}. 2nd edn. New York: Springer.")
add('shap','Shapiro et~al.(2014)',"Shapiro, Dentcheva and Ruszczy{\\'n}ski", "Shapiro, A., Dentcheva, D. and Ruszczy{\\'n}ski, A. (2014) \\emph{Lectures on stochastic programming: modeling and theory}. 2nd edn. Philadelphia: SIAM.")
add('dantz','Dantzig(1955)','Dantzig', j("Dantzig, G.B.",1955,"Linear programming under uncertainty","Management Science",1,"197--206",None,"3--4"))
add('charn','Charnes and Cooper(1959)','Charnes and Cooper', j("Charnes, A. and Cooper, W.W.",1959,"Chance-constrained programming","Management Science",6,"73--79",None,1))
add('hoyl','H{\\o}yland and Wallace(2001)','H{\\o}yland and Wallace', j("H{\\o}yland, K. and Wallace, S.W.",2001,"Generating scenario trees for multistage decision problems","Management Science",47,"295--307","10.1287/mnsc.47.2.295.9834",2))
add('dupa','Dupa{\\v c}ov{\\\'a} et~al.(2003)','Dupa{\\v c}ov{\\\'a}, Gr{\\"o}we-Kuska and R{\\"o}misch', j("Dupa{\\v c}ov{\\\'a}, J., Gr{\\\"o}we-Kuska, N. and R{\\\"o}misch, W.",2003,"Scenario reduction in stochastic programming: an approach using probability metrics","Mathematical Programming",95,"493--511","10.1007/s10107-002-0331-0",3))
add('wang','Wang et~al.(2012)','Wang, Guan and Wang', j("Wang, Q., Guan, Y. and Wang, J.",2012,"A chance-constrained two-stage stochastic program for unit commitment with uncertain wind power output","IEEE Transactions on Power Systems",27,"206--215",None,1))
add('zugno','Zugno and Conejo(2015)','Zugno and Conejo', j("Zugno, M. and Conejo, A.J.",2015,"A robust optimization approach to energy and reserve dispatch in electricity markets","European Journal of Operational Research",247,"659--671",None,2))
add('bert','Bertsimas et~al.(2013)','Bertsimas, Litvinov, Sun, Zhao and Zheng', j("Bertsimas, D., Litvinov, E., Sun, X.A., Zhao, J. and Zheng, T.",2013,"Adaptive robust optimization for the security constrained unit commitment problem","IEEE Transactions on Power Systems",28,"52--63",None,1))
# ---- dependence, resampling and forecast evaluation ----
add('sklar','Sklar(1959)','Sklar', "Sklar, A. (1959) ‘Fonctions de r{\\'e}partition {\\`a} $n$ dimensions et leurs marges’, \\emph{Publications de l’Institut de Statistique de l’Universit{\\'e} de Paris}, 8, pp. 229--231.")
add('nels','Nelsen(2006)','Nelsen', "Nelsen, R.B. (2006) \\emph{An introduction to copulas}. 2nd edn. New York: Springer.")
add('embr','Embrechts et~al.(2002)','Embrechts, McNeil and Straumann', "Embrechts, P., McNeil, A. and Straumann, D. (2002) ‘Correlation and dependence in risk management: properties and pitfalls’, in Dempster, M.A.H. (ed.) \\emph{Risk management: value at risk and beyond}. Cambridge: Cambridge University Press, pp. 176--223.")
add('efron','Efron(1979)','Efron', j("Efron, B.",1979,"Bootstrap methods: another look at the jackknife","The Annals of Statistics",7,"1--26",None,1))
add('kunsch','K{\\\"u}nsch(1989)','K{\\"u}nsch', j("K{\\\"u}nsch, H.R.",1989,"The jackknife and the bootstrap for general stationary observations","The Annals of Statistics",17,"1217--1241","10.1214/aos/1176347265",3))
add('politis94','Politis and Romano(1994)','Politis and Romano', j("Politis, D.N. and Romano, J.P.",1994,"The stationary bootstrap","Journal of the American Statistical Association",89,"1303--1313",None,428))
add('lahiri','Lahiri(2003)','Lahiri', "Lahiri, S.N. (2003) \\emph{Resampling methods for dependent data}. New York: Springer.")
add('gneit','Gneiting and Raftery(2007)','Gneiting and Raftery', j("Gneiting, T. and Raftery, A.E.",2007,"Strictly proper scoring rules, prediction, and estimation","Journal of the American Statistical Association",102,"359--378",None,477))
add('hongfan','Hong and Fan(2016)','Hong and Fan', j("Hong, T. and Fan, S.",2016,"Probabilistic electric load forecasting: a tutorial review","International Journal of Forecasting",32,"914--938","10.1016/j.ijforecast.2015.11.011",3))
add('dieb','Diebold and Mariano(1995)','Diebold and Mariano', j("Diebold, F.X. and Mariano, R.S.",1995,"Comparing predictive accuracy","Journal of Business \\& Economic Statistics",13,"253--263",None,3))
add('cook','Cook(1977)','Cook', j("Cook, R.D.",1977,"Detection of influential observation in linear regression","Technometrics",19,"15--18",None,1))
# ---- data, software and network ----
add('wiese','Wiese et~al.(2019)','Wiese, Schlecht, Bunke, Gerbaulet, Hirth, Jahn, Kunz, Lorenz, M{\\"u}hlenpfordt, Reimann and Schill', j("Wiese, F., Schlecht, I., Bunke, W.-D., Gerbaulet, C., Hirth, L., Jahn, M., Kunz, F., Lorenz, C., M{\\\"u}hlenpfordt, J., Reimann, J. and Schill, W.-P.",2019,"Open Power System Data -- frictionless data for electricity system modelling","Applied Energy",236,"401--409"))
add('hirth18','Hirth et~al.(2018)','Hirth, M{\\"u}hlenpfordt and Bulkeley', j("Hirth, L., M{\\\"u}hlenpfordt, J. and Bulkeley, M.",2018,"The ENTSO-E Transparency Platform -- a review of Europe’s most ambitious electricity data platform","Applied Energy",225,"1054--1067","10.1016/j.apenergy.2018.04.048"))
add('horsch','H{\\"o}rsch et~al.(2018)','H{\\"o}rsch, Hofmann, Schlachtberger and Brown', j("H{\\\"o}rsch, J., Hofmann, F., Schlachtberger, D. and Brown, T.",2018,"PyPSA-Eur: an open optimisation model of the European transmission system","Energy Strategy Reviews",22,"207--215","10.1016/j.esr.2018.08.012"))
add('brown','Brown et~al.(2018)','Brown, H{\\"o}rsch and Schlachtberger', "Brown, T., H{\\\"o}rsch, J. and Schlachtberger, D. (2018) ‘PyPSA: Python for power system analysis’, \\emph{Journal of Open Research Software}, 6(1), article 4. \\doi{10.5334/jors.188}.")
add('numpy','Harris et~al.(2020)','Harris, Millman, van der Walt et~al.', "Harris, C.R., Millman, K.J., van der Walt, S.J. et al. (2020) ‘Array programming with NumPy’, \\emph{Nature}, 585(7825), pp. 357--362. \\doi{10.1038/s41586-020-2649-2}.")
add('scipy','Virtanen et~al.(2020)','Virtanen, Gommers, Oliphant et~al.', "Virtanen, P., Gommers, R., Oliphant, T.E. et al. (2020) ‘SciPy 1.0: fundamental algorithms for scientific computing in Python’, \\emph{Nature Methods}, 17(3), pp. 261--272. \\doi{10.1038/s41592-019-0686-2}.")
add('entsoetp','ENTSO-E(n.d.)','ENTSO-E', "ENTSO-E (n.d.) \\emph{ENTSO-E Transparency Platform}. European Network of Transmission System Operators for Electricity. \\url{https://transparency.entsoe.eu/}.")
add('osm','OpenStreetMap contributors(n.d.)','OpenStreetMap contributors', "OpenStreetMap contributors (n.d.) \\emph{OpenStreetMap}. Open Database Licence. \\url{https://www.openstreetmap.org/copyright}.")
add('natearth','Natural Earth(n.d.)','Natural Earth', "Natural Earth (n.d.) \\emph{Free vector and raster map data}. \\url{https://www.naturalearthdata.com/}.")
# ---- policy and context ----
add('eubal','European Commission(2017)','European Commission', "European Commission (2017) ‘Commission Regulation (EU) 2017/2195 of 23 November 2017 establishing a guideline on electricity balancing’, \\emph{Official Journal of the European Union}, L 312, pp. 6--53. \\url{https://eur-lex.europa.eu/eli/reg/2017/2195/oj}.")
add('eureg','European Parliament and Council(2019)','European Parliament and Council of the European Union', "European Parliament and Council of the European Union (2019) ‘Regulation (EU) 2019/943 of 5 June 2019 on the internal market for electricity’, \\emph{Official Journal of the European Union}, L 158, pp. 54--124. \\url{https://eur-lex.europa.eu/eli/reg/2019/943/oj}.")
add('batz','Batzella(2024)','Batzella', "Batzella, F. (2024) ‘Slowly but surely? Assessing EU actorness in energy sanctions against Russia’, \\emph{Energy Policy}, 192, 114233. \\doi{10.1016/j.enpol.2024.114233}.")

import re, unicodedata
def sortkey(item):
    key, label, authors, body = item
    t = re.sub(r"\\[\"'`^~.=]\{?([A-Za-z])\}?", r"\1", body)
    t = t.replace('{\\o}','o').replace('{\\v c}','c').replace('{\\\"o}','o').replace('{\\\"u}','u')
    return t.lower()
R_sorted = sorted(R, key=sortkey)
out = ["\\begin{thebibliography}{99}", "\\small\\raggedright", "\\setlength{\\itemsep}{3.5pt}", ""]
for key, label, authors, body in R_sorted:
    out.append(f"\\bibitem[{label}]{{{key}}}")
    out.append(body)
    out.append("")
out.append("\\end{thebibliography}")
open('references.tex','w').write('\n'.join(out))
open('refs_keys.txt','w').write('\n'.join(k for k,_,_,_ in R))
print(len(R), 'references written')
