"""
ஜோதிட நிபுணர் — Backend API (Swiss Ephemeris)
Deploy: Render.com / Railway.app (Free)
"""
import swisseph as swe
import json, os
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs

# Tamil Nadu + Major Indian Cities → Lat/Lon
CITIES = {
    "chennai":(13.0827,80.2707),"madurai":(9.9252,78.1198),"coimbatore":(11.0168,76.9558),
    "trichy":(10.7905,78.7047),"tiruchirappalli":(10.7905,78.7047),"salem":(11.6643,78.1460),
    "tirunelveli":(8.7139,77.7567),"erode":(11.3410,77.7172),"vellore":(12.9165,79.1325),
    "thoothukudi":(8.7642,78.1348),"tuticorin":(8.7642,78.1348),"thanjavur":(10.7870,79.1378),
    "dindigul":(10.3624,77.9695),"karur":(10.9601,78.0766),"nagercoil":(8.1833,77.4119),
    "kanchipuram":(12.8342,79.7036),"kumbakonam":(10.9617,79.3881),"rajapalayam":(9.4530,77.5568),
    "sivakasi":(9.4533,77.7981),"pollachi":(10.6609,77.0084),"tiruppur":(11.1085,77.3411),
    "nagapattinam":(10.7672,79.8449),"cuddalore":(11.7480,79.7714),"villupuram":(11.9401,79.4861),
    "perunali":(9.72,78.85),"perambalur":(11.2340,78.8808),"ariyalur":(11.1400,79.0750),
    "pudukkottai":(10.3833,78.8001),"sivagangai":(10.0000,78.4800),"virudhunagar":(9.5850,77.9570),
    "theni":(10.0104,77.4768),"namakkal":(11.2190,78.1674),"tiruvannamalai":(12.2253,79.0747),
    "krishnagiri":(12.5186,78.2137),"dharmapuri":(12.1211,78.1582),"nilgiris":(11.4916,76.7337),
    "ooty":(11.4102,76.6950),"kodaikanal":(10.2381,77.4892),
    "mumbai":(19.0760,72.8777),"delhi":(28.7041,77.1025),"bangalore":(12.9716,77.5946),
    "hyderabad":(17.3850,78.4867),"kolkata":(22.5726,88.3639),"pune":(18.5204,73.8567),
    "ahmedabad":(23.0225,72.5714),"jaipur":(26.9124,75.7873),"lucknow":(26.8467,80.9462),
    "kochi":(9.9312,76.2673),"thiruvananthapuram":(8.5241,76.9366),"pondicherry":(11.9416,79.8083),
    "srirangam":(10.8560,78.6921),"palani":(10.4505,77.5205),"rameswaram":(9.2876,79.3129),
    "kanyakumari":(8.0883,77.5385),"chidambaram":(11.3992,79.6946),
}

RASHIS_TA = ["மேஷம்","ரிஷபம்","மிதுனம்","கடகம்","சிம்மம்","கன்னி","துலாம்","விருச்சிகம்","தனுசு","மகரம்","கும்பம்","மீனம்"]
RASHIS_EN = ["Aries","Taurus","Gemini","Cancer","Leo","Virgo","Libra","Scorpio","Sagittarius","Capricorn","Aquarius","Pisces"]
NAKSHATRAS_TA = ["அசுவினி","பரணி","கார்த்திகை","ரோகிணி","மிருகசீரிடம்","திருவாதிரை","புனர்பூசம்","பூசம்","ஆயில்யம்","மகம்","பூரம்","உத்திரம்","அஸ்தம்","சித்திரை","சுவாதி","விசாகம்","அனுஷம்","கேட்டை","மூலம்","பூராடம்","உத்திராடம்","திருவோணம்","அவிட்டம்","சதயம்","பூரட்டாதி","உத்திரட்டாதி","ரேவதி"]
TITHIS = ["பிரதமை","த்விதியை","திருதியை","சதுர்த்தி","பஞ்சமி","ஷஷ்டி","சப்தமி","அஷ்டமி","நவமி","தசமி","ஏகாதசி","த்வாதசி","திரயோதசி","சதுர்தசி","பௌர்ணமி"]
YOGAMS = ["விஷ்கம்பம்","பிரீதி","ஆயுஷ்மான்","சௌபாக்யம்","சோபனம்","அதிகண்டம்","சுகர்மம்","திருதி","சூலம்","கண்டம்","விருத்தி","துருவம்","வ்யாகாதம்","ஹர்ஷணம்","வஜ்ரம்","சித்தி","வ்யதீபாதம்","வரீயான்","பரிகம்","சிவம்","சித்தம்","சாத்தியம்","சுபம்","சுப்ரம்","பிராம்யம்","ஐந்திரம்","வைத்ருதி"]
KARANAMS = ["பவம்","பாலவம்","கௌலவம்","தைதுலம்","கரம்","வணிசை","விஷ்டி","சகுனி","சதுஷ்பாதம்","நாகம்","கிம்ஸ்துக்னம்"]

PLANETS = [
    ("Sun","சூரியன்","☉",swe.SUN),("Moon","சந்திரன்","☽",swe.MOON),
    ("Mars","செவ்வாய்","♂",swe.MARS),("Mercury","புதன்","☿",swe.MERCURY),
    ("Jupiter","குரு","♃",swe.JUPITER),("Venus","சுக்கிரன்","♀",swe.VENUS),
    ("Saturn","சனி","♄",swe.SATURN),
]

DASHA_LORDS = [("கேது",7),("சுக்கிரன்",20),("சூரியன்",6),("சந்திரன்",10),("செவ்வாய்",7),("ராகு",18),("குரு",16),("சனி",19),("புதன்",17)]
NAK_DASHA = [0,1,2,3,4,5,6,7,8]*3

def to_dms(deg):
    d=int(deg); mf=(deg-d)*60; m=int(mf); s=int((mf-m)*60)
    return f"{d}:{m:02d}:{s:02d}"

def compute(year,month,day,hour,minute,lat,lon,tz=5.5):
    swe.set_ephe_path(None)
    swe.set_sid_mode(swe.SIDM_LAHIRI)
    h_dec = hour+minute/60.0
    h_utc = h_dec - tz
    adj_day=day
    if h_utc<0: h_utc+=24; adj_day-=1
    elif h_utc>=24: h_utc-=24; adj_day+=1
    jd = swe.julday(year,month,adj_day,h_utc)
    aya = swe.get_ayanamsa(jd)

    # Ascendant
    houses = swe.houses(jd,lat,lon,b'P')
    asc_sid = (houses[1][0]-aya)%360
    lagna_r = int(asc_sid/30)
    lagna_nak = int(asc_sid/(360/27))
    lagna_pada = int((asc_sid%(360/27))/(360/108))+1

    result = {
        "success":True,"engine":"Swiss Ephemeris (NASA JPL DE431)","ayanamsa":round(aya,4),
        "lagna":{"rashi":lagna_r,"rashi_ta":RASHIS_TA[lagna_r],"rashi_en":RASHIS_EN[lagna_r],
                 "degree":round(asc_sid%30,2),"dms":to_dms(asc_sid),"fullLong":round(asc_sid,2),
                 "nakshatra_ta":NAKSHATRAS_TA[lagna_nak],"pada":lagna_pada},
        "planets":[]
    }

    sun_sid=moon_sid=0
    for en,ta,sym,pid in PLANETS:
        pos=swe.calc_ut(jd,pid)[0]
        sid=(pos[0]-aya)%360
        r=int(sid/30); deg=round(sid%30,2)
        nak=int(sid/(360/27)); pada=int((sid%(360/27))/(360/108))+1
        house=((r-lagna_r+12)%12)+1
        if en=="Sun": sun_sid=sid
        if en=="Moon": moon_sid=sid
        result["planets"].append({
            "en":en,"ta":ta,"symbol":sym,"rashi":r,"rashi_ta":RASHIS_TA[r],"rashi_en":RASHIS_EN[r],
            "degree":deg,"dms":to_dms(sid),"fullLong":round(sid,2),
            "nakshatra_ta":NAKSHATRAS_TA[nak],"pada":pada,"house":house
        })

    # Rahu & Ketu
    rahu_pos=swe.calc_ut(jd,swe.MEAN_NODE)[0]
    rahu_sid=(rahu_pos[0]-aya)%360; ketu_sid=(rahu_sid+180)%360
    for name,ta,sym,sid in [("Rahu","ராகு","☊",rahu_sid),("Ketu","கேது","☋",ketu_sid)]:
        r=int(sid/30); nak=int(sid/(360/27)); pada=int((sid%(360/27))/(360/108))+1
        result["planets"].append({
            "en":name,"ta":ta,"symbol":sym,"rashi":r,"rashi_ta":RASHIS_TA[r],"rashi_en":RASHIS_EN[r],
            "degree":round(sid%30,2),"dms":to_dms(sid),"fullLong":round(sid,2),
            "nakshatra_ta":NAKSHATRAS_TA[nak],"pada":pada,"house":((r-lagna_r+12)%12)+1
        })

    # Tithi, Yogam, Karanam
    tithi_ang=(moon_sid-sun_sid)%360
    tithi_idx=int(tithi_ang/12)
    result["tithi"]=TITHIS[tithi_idx%15]
    result["paksham"]="சுக்லபக்ஷம் (வளர்பிறை)" if tithi_idx<15 else "கிருஷ்ணபக்ஷம் (தேய்பிறை)"
    yoga_ang=(sun_sid+moon_sid)%360
    result["yogam"]=YOGAMS[int(yoga_ang/(360/27))%27]
    result["karanam"]=KARANAMS[int(tithi_ang/6)%11]

    # Moon details
    moon_nak=int(moon_sid/(360/27))
    moon_pada=int((moon_sid%(360/27))/(360/108))+1
    result["moon_rashi_ta"]=RASHIS_TA[int(moon_sid/30)]
    result["nakshatra_ta"]=NAKSHATRAS_TA[moon_nak]
    result["nakshatra_pada"]=moon_pada
    result["sun_rashi_ta"]=RASHIS_TA[int(sun_sid/30)]

    # Dasha
    lord_idx=NAK_DASHA[moon_nak]
    lord=DASHA_LORDS[lord_idx]
    nak_start=moon_nak*(360/27)
    remaining=1-((moon_sid-nak_start)/(360/27))
    balance_years=round(lord[1]*remaining,1)
    result["dasha"]={"lord":lord[0],"balance_years":balance_years}

    return result

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        parsed=urlparse(self.path)
        if parsed.path=="/api/horoscope":
            params=parse_qs(parsed.query)
            try:
                year=int(params.get("year",[2000])[0])
                month=int(params.get("month",[1])[0])
                day=int(params.get("day",[1])[0])
                hour=int(params.get("hour",[6])[0])
                minute=int(params.get("minute",[0])[0])
                city=params.get("city",["chennai"])[0].lower().strip()
                tz=float(params.get("tz",[5.5])[0])

                # City lookup
                lat=float(params.get("lat",[0])[0])
                lon=float(params.get("lon",[0])[0])
                if lat==0 and lon==0:
                    coords=CITIES.get(city,(13.0827,80.2707))
                    lat,lon=coords[0],coords[1]

                r=compute(year,month,day,hour,minute,lat,lon,tz)
                r["coordinates"]={"lat":lat,"lon":lon,"city":city}
                self._json(200,r)
            except Exception as e:
                self._json(500,{"success":False,"error":str(e)})
        else:
            self._json(200,{"service":"Jothida Nipunar API","engine":"Swiss Ephemeris","status":"running"})

    def do_OPTIONS(self):
        self.send_response(200)
        self._cors()
        self.end_headers()

    def _cors(self):
        self.send_header("Access-Control-Allow-Origin","*")
        self.send_header("Access-Control-Allow-Methods","GET,OPTIONS")
        self.send_header("Access-Control-Allow-Headers","Content-Type")

    def _json(self,code,data):
        r=json.dumps(data,ensure_ascii=False,indent=2)
        self.send_response(code)
        self.send_header("Content-Type","application/json; charset=utf-8")
        self._cors()
        self.end_headers()
        self.wfile.write(r.encode("utf-8"))

    def log_message(self,f,*a): print(f"[API] {a[0]}")

if __name__=="__main__":
    port=int(os.environ.get("PORT",8080))
    print(f"Jothida API on port {port}")
    HTTPServer(("0.0.0.0",port),Handler).serve_forever()
