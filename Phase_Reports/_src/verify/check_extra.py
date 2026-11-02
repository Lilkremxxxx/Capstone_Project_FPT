import json,time,urllib.request,urllib.parse
UA={"User-Agent":"FinSTAR-report-refcheck/1.0"}
def get(u):
    return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=40).read()
dois=["10.1093/rfs/hhaa009","10.1093/rfs/hhv059","10.1162/neco.1997.9.8.1735","10.1145/2939672.2939785","10.1186/s12864-019-6413-7","10.1214/aos/1176347265","10.18653/v1/N19-1357"]
for d in dois:
    m=json.loads(get("https://api.crossref.org/works/"+urllib.parse.quote(d)))["message"]
    print(d,"|",m.get("title"),"|",[a.get("family") for a in m.get("author",[])][:6],m.get("issued",{}).get("date-parts"),m.get("container-title"),m.get("volume"),m.get("issue"),m.get("page"))
    time.sleep(.3)
import xml.etree.ElementTree as ET
ns={"a":"http://www.w3.org/2005/Atom"}
for i in ["2305.14314","2106.09685","2407.10671","1908.10063","2009.11189"]:
    b=get("http://export.arxiv.org/api/query?id_list="+i)
    e=ET.fromstring(b).find("a:entry",ns)
    print(i,"|"," ".join(e.find("a:title",ns).text.split()),"|",[x.find("a:name",ns).text for x in e.findall("a:author",ns)][:4]); time.sleep(3.2)
for u in ["https://proceedings.mlr.press/v235/goswami24a.html","https://proceedings.iclr.cc/paper_files/paper/2024/hash/680b2a8135b9c71278a09cafb605869e-Abstract-Conference.html","https://openreview.net/forum?id=Jbdc0vTOcol","https://aclanthology.org/2024.lrec-main.69/"]:
    try:
        h=get(u).decode("utf8","ignore")
        import re
        print(u,"|",re.findall(r"<title>(.*?)</title>",h,re.S)[:1],"|",re.findall(r'citation_(?:firstpage|lastpage|conference_title|journal_title|volume)" content="([^"]+)"',h)[:6])
    except Exception as e: print(u,"ERR",e)
