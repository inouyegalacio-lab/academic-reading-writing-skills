"""Common journal-article subset; APA plain text / GB numeric bibliography."""
def format_article(r,style):
    required=("authors","year","title","journal","volume","pages")
    missing=[k for k in required if not r.get(k)]
    if missing:raise ValueError("Incomplete journal article: "+", ".join(missing))
    if r.get("type","article")!="article":raise ValueError("Only journal articles supported")
    authors=r["authors"]
    if not all(a.get("family") for a in authors):raise ValueError("Missing surname")
    if style=="APA7" and len(authors)>20:raise ValueError("Use CSL for more than 20 authors")
    def author(a):
        initials=[w[0].upper() for w in a.get("given","").split() if w]
        if not initials:return a["family"]
        if style=="APA7":
            given = a.get("given","").split()
            groups = ["-".join(part[0].upper()+"." for part in word.split("-") if part)
                      for word in given]
            return a["family"]+", "+" ".join(groups)
        return a["family"].upper()+" "+" ".join(initials)
    names=list(map(author,authors)); issue=f'({r["issue"]})' if r.get("issue") else ""
    if style=="APA7":
        who=", ".join(names[:-1])+", & "+names[-1] if len(names)>1 else names[0]
        text=f'{who} ({r["year"]}{r.get("year_suffix","")}). {r["title"].rstrip(".")}. {r["journal"]}, {r["volume"]}{issue}, {r["pages"]}.'
    elif style=="GB/T7714-2015":
        who=", ".join(names[:3])+((", 等" if r.get("language")=="zh" else ", et al") if len(names)>3 else "")
        text=f'{who}. {r["title"].rstrip(".")}[J]. {r["journal"]}, {r["year"]}, {r["volume"]}{issue}: {r["pages"]}.'
    else:raise ValueError("Unsupported style: "+style)
    doi=r.get("doi","")
    if doi.startswith("https://doi.org/"):doi=doi[len("https://doi.org/"):]
    return text+((" https://doi.org/"+doi if style=="APA7" else " DOI: "+doi+".") if doi else "")

def author_year(record):
    """Parenthetical label for the supported APA journal-article subset."""
    names=[a["family"] for a in record["authors"]]
    name=names[0]+" et al." if len(names)>=3 else " & ".join(names)
    return name+", "+str(record["year"])+record.get("year_suffix","")
