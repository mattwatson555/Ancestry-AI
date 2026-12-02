#!/usr/bin/env python3
"""One-off: apply the 2026-12-02 (second session) research findings to data/ancestors.json.

Kept in the repo so the change is reviewable and repeatable. Each person added or
changed here cites its sources; index-only people stay unconfirmed_lead.
"""
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "ancestors.json"
d = json.loads(DATA.read_text(encoding="utf-8"))
people = {p["ahnentafel"]: p for p in d["people"]}

FG = "https://www.findagrave.com/memorial/"
AI = "https://www.ancestry.com/genealogy/records/"


def fg(mid, text):
    return {"source": "findagrave", "citation": f"Memorial {mid}: {text}", "url": f"{FG}{mid}"}


def ai(slug, text):
    return {"source": "ancestry_index", "citation": text, "url": f"{AI}{slug}"}


def rel(a):
    g = int(math.log2(a))
    male = a % 2 == 0
    base = "father" if male else "mother"
    if g == 1:
        return base
    if g == 2:
        return "grand" + base
    if g == 3:
        return "great-grand" + base
    return f"{g - 2}x great-grand{base}"


def ev(date=None, place=None, sources=(), **kw):
    e = {}
    if date:
        e["date"] = date
    if place:
        e["place"] = place
    e.update(kw)
    e["sources"] = list(sources)
    return e


def put(a, name, status, summary, facts, note, sources, needs_check=False, **events):
    """Create or replace person a, keeping parent links consistent."""
    old = people.get(a, {})
    p = {
        "ahnentafel": a,
        "generation": int(math.log2(a)),
        "relationship_to_matthew": rel(a),
        "name": name,
        "status": status,
        "needs_check": needs_check,
    }
    p.update(events)
    p["sources"] = sources
    disp = {"summary": summary, "facts": facts}
    if old.get("display", {}).get("chart_anchor"):
        disp["chart_anchor"] = old["display"]["chart_anchor"]
    p["display"] = disp
    p["note"] = note
    people[a] = p
    return p


def update(a, **kw):
    p = people[a]
    for k, v in kw.items():
        if k == "add_sources":
            p["sources"].extend(v)
        elif k == "facts":
            p["display"]["facts"] = v
        elif k == "summary":
            p["display"]["summary"] = v
        else:
            p[k] = v
    return p


def nm(full, given=None, middle=None, surname=None, **kw):
    n = {"full": full}
    if given:
        n["given"] = given
    if middle:
        n["middle"] = middle
    if surname:
        n["surname"] = surname
    n.update(kw)
    return n


LEAD_NOTE = "Only in other members' online trees (via the Ancestry index). Treat as a lead until a record confirms it."

# ---------------------------------------------------------------- Clayton
update(9,
       name=nm("Mary D'Aubert Clayton", "Mary", "D'Aubert", "Clayton", married_surname="Watson",
               also_recorded_as=[{"name": "Mary D Clayton", "sources": ["ancestry_tree"]}]),
       birth=ev("1920-09-21", "Rowan County, North Carolina", ["ancestry_index"]),
       death=ev("2004-05-01", "Dahlonega, Lumpkin County, Georgia", ["ancestry_index"]),
       marriages=[{"spouse_ahnentafel": 8, "sources": ["ancestry_index"]}],
       summary="1920 – 2004",
       facts=["Born 21 Sep 1920 in Rowan County, North Carolina",
              "Married William Charles Watson",
              "Died 1 May 2004 in Dahlonega, Georgia",
              "Daughter of Henry Delamar Clayton and Marjorie Louise Icard"],
       note=("The \"D\" is D'Aubert. Ancestry's index (built from members' trees) has Mary D'Aubert Clayton, "
             "born 1920, who married William Charles Watson, with parents Henry Delamar Clayton and Marjorie "
             "Louise Icard. That fits your tree exactly. Still worth confirming with her 1940 census entry or "
             "her marriage record."),
       add_sources=[ai("mary-d-aubert-clayton-24-175z2",
                       "Mary D'Aubert Clayton, b. 21 Sep 1920 Rowan, NC, d. 1 May 2004 Dahlonega, GA; married "
                       "William Charles Watson; parents Henry Delamar Clayton and Marjorie Louise Icard")])

update(8, marriages=[{"spouse_ahnentafel": 9, "sources": ["ancestry_index"]}])

put(18, nm("Henry Delamar Clayton", "Henry", "Delamar", "Clayton",
           also_recorded_as=[{"name": "Henry D Clayton", "sources": ["ancestry_tree"]},
                             {"name": "Henry Delmar Clayton", "sources": ["findagrave"]}]),
    "ancestry_or_public_records_only", "1898 – 1960",
    ["Born 6 Oct 1898 in Clayton, Barbour County, Alabama",
     "Married Marjorie Louise Icard",
     "Died 27 Sep 1960 in Huntersville, North Carolina; buried at St. Mark's Episcopal Church",
     "Son of Thomas N Clayton Sr. and Leonora \"Nora\" Jennings"],
    ("Now identified. Ancestry's index links this Henry to wife Marjorie Louise Icard and daughter Mary D'Aubert "
     "Clayton, who married William Charles Watson, so he's the Henry D Clayton in your tree. His parents were "
     "Thomas N Clayton Sr. and Nora Jennings, not a son of the General. See the Clayton section."),
    [{"source": "ancestry_tree", "citation": "In Matt's tree as Mary's father",
      "image": "sources/ancestry-screenshots/03-tree-clayton-side.jpg"},
     ai("henry-delamar-clayton-24-1377b",
        "Henry Delamar Clayton, b. 6 Oct 1898 Clayton, Barbour Co., AL, d. 27 Sep 1960 Mecklenburg, NC; parents "
        "Thomas N Clayton and Leonora (Nora) Jennings; wife Marjorie Louise Icard; child Mary D'Aubert Clayton"),
     fg(90825542, "Henry Delmar Clayton, 6 Oct 1898 Barbour Co., AL – 27 Sep 1960 Huntersville, NC; St. Mark's "
                  "Episcopal Church"),
     {"source": "billiongraves", "citation": "Henry Delmar Clayton \"Sr.\""}],
    birth=ev("1898-10-06", "Clayton, Barbour County, Alabama", ["ancestry_index", "findagrave"]),
    death=ev("1960-09-27", "Huntersville, Mecklenburg County, North Carolina", ["ancestry_index", "findagrave"]),
    burial=ev(None, "St. Mark's Episcopal Church, Huntersville, NC", ["findagrave", "billiongraves"]),
    marriages=[{"spouse_ahnentafel": 19, "sources": ["ancestry_index"]}])
people[18].pop("candidate_match", None)

put(19, nm("Marjorie Louise Icard", "Marjorie", "Louise", "Icard", married_surname="Clayton",
           also_recorded_as=[{"name": "Majorie L Lekerd", "sources": ["ancestry_tree"]},
                             {"name": "Marjorie I. Clayton", "sources": ["findagrave"]}]),
    "ancestry_or_public_records_only", "1901 – 1992",
    ["Born 27 Sep 1901 in Catawba County, North Carolina",
     "Died 30 Apr 1992 in Asheville, North Carolina",
     "Buried at Grace Episcopal Church Garden Cemetery, Asheville",
     "Your tree spells her \"Majorie L Lekerd\""],
    ("\"Lekerd\" was a mistranscription of Icard. Ancestry's index has Marjorie Louise Icard married to Henry "
     "Delamar Clayton, and Find a Grave has a Marjorie I. Clayton (1901–1992) in the same Asheville churchyard "
     "as Henry D Clayton IV."),
    [{"source": "ancestry_tree", "citation": "In Matt's tree as \"Majorie L Lekerd\""},
     ai("marjorie-icard-24-1377f",
        "Marjorie Icard, b. 27 Sep 1901 Catawba, NC, d. 30 Apr 1992 Asheville, NC; parents William Robert Icard "
        "and Minnie Florence Bass; married Henry Delamar Clayton"),
     fg(182954745, "Marjorie I. Clayton, 1901–1992, Grace Episcopal Church Garden Cemetery, Asheville")],
    birth=ev("1901-09-27", "Catawba County, North Carolina", ["ancestry_index"]),
    death=ev("1992-04-30", "Asheville, Buncombe County, North Carolina", ["ancestry_index", "findagrave"]),
    burial=ev(None, "Grace Episcopal Church Garden Cemetery, Asheville, NC", ["findagrave"]))

put(36, nm("Thomas N Clayton Sr.", "Thomas", "N", "Clayton", suffix="Sr."),
    "ancestry_or_public_records_only", "1858 – 1941",
    ["Born 1858; died 1941", "Married Leonora \"Nora\" Jennings in 1880",
     "Buried in Fairview Cemetery, Eufaula, Barbour County, Alabama",
     "Son Thomas N Clayton Jr. (1894–1976) is buried beside him"],
    ("Henry's father, per Ancestry's index. He isn't among the General's children, but he's buried in the same "
     "Eufaula cemetery as the General's family, and he named a son Henry Delamar. His own parents would show how "
     "(or whether) he connects to the General."),
    [ai("henry-delamar-clayton-24-1377b", "Father of Henry Delamar Clayton"),
     fg(128559968, "Thomas N Clayton Sr., 1858–1941, Fairview Cemetery, Eufaula; wife Leonora J Clayton (m. 1880)")],
    birth=ev("1858", None, ["findagrave"]), death=ev("1941", None, ["findagrave"]),
    burial=ev(None, "Fairview Cemetery, Eufaula, Barbour County, Alabama", ["findagrave"]),
    marriages=[{"date": "1880", "spouse_ahnentafel": 37, "sources": ["findagrave"]}])
people[36].pop("candidates", None)

put(37, nm("Leonora \"Nora\" Jennings", "Leonora", None, "Jennings", nickname="Nora", married_surname="Clayton"),
    "ancestry_or_public_records_only", "1862 – 1926",
    ["Born 1862; died 1926", "Married Thomas N Clayton in 1880",
     "Buried in Fairview Cemetery, Eufaula, Alabama", "Daughter of Dr. Leonidas A. Jennings"],
    "Henry's mother, per Ancestry's index. Her Find a Grave memorial links her to her father and husband.",
    [ai("henry-delamar-clayton-24-1377b", "Mother of Henry Delamar Clayton: Leonora (Nora) Jennings, 1862–1926"),
     fg(128559941, "Leonora J Clayton, 1862–1926, Fairview Cemetery, Eufaula; father Dr. Leonidas Albert Jennings")],
    birth=ev("1862", None, ["findagrave"]), death=ev("1926", None, ["findagrave"]),
    burial=ev(None, "Fairview Cemetery, Eufaula, Barbour County, Alabama", ["findagrave"]))

put(74, nm("Dr. Leonidas Albert \"Lee\" Jennings", "Leonidas", "Albert", "Jennings", prefix="Dr.", nickname="Lee"),
    "ancestry_or_public_records_only", "1826 – 1883",
    ["Born Nov 1826; died 16 Oct 1883", "Physician",
     "Married Mary M. Pon on June 20, 1850 in Claiborne Parish, Louisiana",
     "Children Mary E, Bartlett H, William L and Nora; later married Albina Bedell"],
    "From his Find a Grave memorial and its biography (user-contributed).",
    [fg(33531590, "Dr. Leonidas Albert \"Lee\" Jennings, Nov 1826 – 16 Oct 1883, Haw Ridge Cemetery; biography")],
    birth=ev("1826-11", None, ["findagrave"]), death=ev("1883-10-16", None, ["findagrave"]),
    burial=ev(None, "Haw Ridge Cemetery", ["findagrave"]),
    marriages=[{"date": "1850-06-20", "place": "Claiborne Parish, Louisiana", "spouse_ahnentafel": 75,
                "sources": ["findagrave"]}],
    occupation="Physician")

put(75, nm("Mary M. Pon", "Mary", "M.", "Pon", married_surname="Jennings"), "ancestry_or_public_records_only", "",
    ["Married Leonidas Jennings on June 20, 1850 in Claiborne Parish, Louisiana", "Died in the early 1870s"],
    "Named only in Dr. Jennings's Find a Grave biography. That Nora is her daughter rests on the same biography.",
    [fg(33531590, "Biography of Dr. Leonidas Jennings names his first wife Mary M. Pon")])

put(148, nm("Creed Marklem Jennings", "Creed", "Marklem", "Jennings"), "ancestry_or_public_records_only", "",
    ["Father of Dr. Leonidas Jennings"], "Named in Dr. Jennings's Find a Grave biography.",
    [fg(33531590, "Biography: oldest son of Creed Marklem Jennings and Sarah Warren Bailey")])
put(149, nm("Sarah Warren Bailey", "Sarah", "Warren", "Bailey", married_surname="Jennings"),
    "ancestry_or_public_records_only", "1810 – 1853", ["Born 1810; died 1853", "Mother of Dr. Leonidas Jennings"],
    "Linked as his mother on Find a Grave.",
    [fg(105977171, "Sarah Warren Bailey Jennings, 1810–1853")],
    birth=ev("1810", None, ["findagrave"]), death=ev("1853", None, ["findagrave"]))

put(38, nm("William Robert Icard", "William", "Robert", "Icard"), "unconfirmed_lead", "1873 – 1947",
    ["Born 11 Nov 1873 in Caldwell County, North Carolina", "Married Minnie Florence Bass",
     "Died 14 Feb 1947 in Catawba County, North Carolina"], LEAD_NOTE,
    [ai("william-robert-icard-24-y87s", "William Robert Icard, b. 11 Nov 1873 Caldwell, NC, d. 14 Feb 1947 Catawba, "
        "NC; parents John Icard and Mary Elizabeth Aiken")],
    birth=ev("1873-11-11", "Caldwell County, North Carolina", ["online_trees"]),
    death=ev("1947-02-14", "Catawba County, North Carolina", ["online_trees"]))
put(39, nm("Minnie Florence Bass", "Minnie", "Florence", "Bass", married_surname="Icard"), "unconfirmed_lead",
    "1878 – 1949", ["Born 1878; died 1949"], LEAD_NOTE,
    [ai("marjorie-icard-24-1377f", "Mother of Marjorie Icard: Minnie Florence Bass, 1878–1949")],
    birth=ev("1878", None, ["online_trees"]), death=ev("1949", None, ["online_trees"]))
put(76, nm("John Icard", "John", None, "Icard"), "unconfirmed_lead", "1847 – 1930", ["Born 1847; died 1930"],
    LEAD_NOTE, [ai("william-robert-icard-24-y87s", "Father of William Robert Icard: John Icard, 1847–1930")],
    birth=ev("1847", None, ["online_trees"]), death=ev("1930", None, ["online_trees"]))
put(77, nm("Mary Elizabeth Aiken", "Mary", "Elizabeth", "Aiken", married_surname="Icard"), "unconfirmed_lead",
    "1852 – 1925", ["Born 1852; died 1925"], LEAD_NOTE,
    [ai("william-robert-icard-24-y87s", "Mother of William Robert Icard: Mary Elizabeth Aiken, 1852–1925")],
    birth=ev("1852", None, ["online_trees"]), death=ev("1925", None, ["online_trees"]))

# The General and Victoria were placeholders at 72/73 for a link that the records don't support.
people.pop(72, None)
people.pop(73, None)

# ---------------------------------------------------------------- Noyes
update(24, name=nm("John William Noyes", "John", "William", "Noyes",
                   also_recorded_as=[{"name": "John Wilmar Noyes", "sources": ["findagrave"]}]),
       birth=ev("1871-08-27", "Lawrence, Indiana", ["record_book"],
                alternatives=[{"date": "1871-08-27", "place": "Manchester, Dearborn County, Indiana",
                               "sources": ["findagrave"]}]),
       marriages=[{"date_text": "Oct 10, 190_", "place": "Nebraska", "qualifier": "uncertain",
                   "note": "The last digit of the year is hard to read. Find a Grave gives 1906.",
                   "spouse_ahnentafel": 25, "sources": ["record_book"],
                   "alternatives": [{"date": "1906", "sources": ["findagrave"]}]}],
       burial=ev(None, "White Lake Cemetery, White Lake, Aurora County, South Dakota", ["findagrave"]),
       facts=["Born Aug 27, 1871 in Indiana (the book says Lawrence; Find a Grave says Manchester, Dearborn County)",
              "Farmer",
              "Married Charlotte Browne on Oct 10, 190_ in Nebraska; Find a Grave gives 1906",
              "Died June 13, 1956 in Jerauld County, SD; buried at White Lake"],
       note=("Find a Grave calls him John Wilmar Noyes, with the same birth and death dates as the book, and links "
             "him to Strange A. and Relda Noyes. \"Lawrence\" in the book is probably Lawrenceburg, the Dearborn "
             "County seat."),
       add_sources=[fg(300495558, "John Wilmar Noyes, 27 Aug 1871 Manchester, Dearborn Co., IN – 13 Jun 1956 "
                                  "Jerauld Co., SD; White Lake Cemetery; m. 1906")])

put(48, nm("Strange A. Noyes", "Strange", "A.", "Noyes",
           also_recorded_as=[{"name": "Strange W. Noyes", "sources": ["record_book"]},
                             {"name": "Strange Noyse", "sources": ["findagrave"]}]),
    "book_and_records_agree", "1831/1840 – 1911/1913",
    ["The book says born 1840; Find a Grave says 1833; other trees say Jan 1831 in Shelby County, Indiana",
     "Married Sarah G. Kelley on 1 Jan 1859 in Lawrenceburg, Indiana; she died in 1863",
     "Married Relda Courtney in 1865",
     "The book says died 1911; Find a Grave says 1 Dec 1913 in Cass County, Iowa; buried in Atlantic, Iowa"],
    ("Find a Grave lists him as Strange A. Noyes, husband of Relda and father of John Wilmar Noyes (1871–1956), "
     "so he's the book's Strange W. The middle initial and both dates disagree. Online trees name his parents as "
     "Hugh Noyes and Martha Heustis."),
    [{"source": "record_book", "citation": "Parents of John William Noyes"},
     fg(300508683, "Strange A. Noyes, 1833 – 1 Dec 1913 Cass Co., IA; Atlantic Cemetery; spouses Sarah G. Kelley "
                   "(m. 1859) and Relda (m. 1865)"),
     ai("strange-a-noyes-24-6xr1ns", "Strange A. Noyes, b. Jan 1831 Shelby, IN; parents Hugh Noyes and Martha "
                                     "Heustis; wife Zerelda Courtney")],
    needs_check=True,
    birth=ev("1840", None, ["record_book"],
             alternatives=[{"date": "1833", "sources": ["findagrave"]},
                           {"date": "1831-01", "place": "Shelby County, Indiana", "sources": ["online_trees"]}]),
    death=ev("1911", None, ["record_book"],
             alternatives=[{"date": "1913-12-01", "place": "Cass County, Iowa", "sources": ["findagrave"]}]),
    burial=ev(None, "Atlantic Cemetery, Atlantic, Cass County, Iowa", ["findagrave"]),
    marriages=[{"date": "1865", "spouse_ahnentafel": 49, "sources": ["findagrave"]}])

put(49, nm("Zerelda \"Relda\" Courtney", "Zerelda", None, "Courtney", nickname="Relda", married_surname="Noyes"),
    "book_and_records_agree", "1838/1839 – 1918",
    ["The book says born 1838; Find a Grave says 14 Oct 1839", "Married Strange Noyes in 1865",
     "Died 1 May 1918; buried in Tamora Cemetery, Seward County, Nebraska"],
    ("\"Relda\" is short for Zerelda, as other members' trees write it. Her Find a Grave memorial lists her six "
     "children with Strange, including John Wilmar Noyes. Seward County is where her grandson Earl was born."),
    [{"source": "record_book", "citation": "Parents of John William Noyes"},
     fg(207370139, "Relda Noyes, 14 Oct 1839 – 1 May 1918, Tamora Cemetery, Seward Co., NE"),
     ai("strange-a-noyes-24-6xr1ns", "Wife of Strange A. Noyes: Zerelda Courtney, 1839–1918")],
    needs_check=True,
    birth=ev("1838", None, ["record_book"], alternatives=[{"date": "1839-10-14", "sources": ["findagrave"]}]),
    death=ev("1918-05-01", None, ["record_book", "findagrave"]),
    burial=ev(None, "Tamora Cemetery, Tamora, Seward County, Nebraska", ["findagrave"]))

put(96, nm("Hugh Noyes", "Hugh", None, "Noyes"), "unconfirmed_lead", "1803 – 1845",
    ["Born 1803 in Pownal, Cumberland County, Maine", "Died 20 May 1845 in Manchester, Dearborn County, Indiana"],
    LEAD_NOTE + " Manchester, Indiana is also where John William Noyes was born, which fits.",
    [ai("hugh-noyes-24-2j1dw", "Hugh Noyes, b. 1803 Pownal, ME, d. 20 May 1845 Manchester, Dearborn Co., IN; "
                               "parents Israel Noyes and Elizabeth Prince; wife Martha Heustis")],
    birth=ev("1803", "Pownal, Cumberland County, Maine", ["online_trees"]),
    death=ev("1845-05-20", "Manchester, Dearborn County, Indiana", ["online_trees"]))
put(97, nm("Martha Heustis", "Martha", None, "Heustis", married_surname="Noyes"), "unconfirmed_lead",
    "1811 – 1845", ["Born 1811; died 1845"], LEAD_NOTE,
    [ai("strange-a-noyes-24-6xr1ns", "Mother of Strange A. Noyes: Martha Heustis, 1811–1845")],
    birth=ev("1811", None, ["online_trees"]), death=ev("1845", None, ["online_trees"]))
put(192, nm("Israel Noyes", "Israel", None, "Noyes"), "unconfirmed_lead", "1775 – 1826", ["Born 1775; died 1826"],
    LEAD_NOTE, [ai("hugh-noyes-24-2j1dw", "Father of Hugh Noyes: Israel Noyes, 1775–1826")],
    birth=ev("1775", None, ["online_trees"]), death=ev("1826", None, ["online_trees"]))
put(193, nm("Elizabeth Prince", "Elizabeth", None, "Prince", married_surname="Noyes"), "unconfirmed_lead",
    "1767 – 1859", ["Born 1767; died 1859"], LEAD_NOTE,
    [ai("hugh-noyes-24-2j1dw", "Mother of Hugh Noyes: Elizabeth Prince, 1767–1859")],
    birth=ev("1767", None, ["online_trees"]), death=ev("1859", None, ["online_trees"]))

# ---------------------------------------------------------------- Browne / Swanton
update(25, birth=ev("1883-05-21", "Inland, Clay County, Nebraska", ["record_book", "findagrave"],
                    alternatives=[{"date": "1884-05", "place": "Nebraska", "sources": ["ancestry_index"]}]),
       burial=ev(None, "White Lake Cemetery, White Lake, Aurora County, South Dakota", ["findagrave"]),
       facts=["Born May 21, 1883 in Inland, Clay County, Nebraska (book and Find a Grave; the index says May 1884)",
              "Married John William Noyes", "Died May 1, 1966 in Mitchell, Davison County, SD; buried at White Lake"],
       add_sources=[fg(300495548, "Charlotte Browne Noyes, 21 May 1883 Inland, Clay Co., NE – 1 May 1966; "
                                  "White Lake Cemetery")])
people[25]["needs_check"] = False
people[25]["note"] = ("Find a Grave agrees with the book on 21 May 1883, so 1883 is now two sources against one. "
                      "The 1900 census would settle it for good.")

update(50, name=nm("Stephen Lewellen Browne", "Stephen", "Lewellen", "Browne",
                   also_recorded_as=[{"name": "Stephen W. Browne", "sources": ["record_book"]},
                                     {"name": "Stephen L Browne", "sources": ["ancestry_index"]}]),
       death=ev("1921-07-12", "White Lake, Aurora County, South Dakota", ["findagrave", "ancestry_index"],
                alternatives=[{"date": "1922", "qualifier": "about", "place": "White Lake, South Dakota",
                               "sources": ["record_book"]}]),
       burial=ev(None, "Inland Cemetery, Clay County, Nebraska", ["findagrave"]),
       marriages=[{"date": "1882", "spouse_ahnentafel": 51, "sources": ["findagrave"]}],
       summary="1859 – 1921",
       facts=["Born 21 Sep 1859 in Ireland", "Married Anna May Swanton in 1882",
              "Died 12 Jul 1921 in White Lake, SD (the book says about 1922); buried in Inland, Nebraska"],
       note=("Find a Grave gives his middle name as Lewellen, so the index's \"L.\" is right and the book's \"W.\" "
             "probably came from his father, Stephen William. His mother Patience has her own grave in the same "
             "Inland cemetery (she died in 1901), so the parents are a real earlier generation, not a duplicate."),
       add_sources=[fg(74309075, "Stephen Lewellen Browne, 21 Sep 1859 Ireland – 12 Jul 1921 White Lake, SD; "
                                 "Inland Cemetery, Clay Co., NE; parent Patience Browne; wife Anna May Swanton "
                                 "(m. 1882)")])

put(100, nm("Stephen William Browne", "Stephen", "William", "Browne"), "unconfirmed_lead", "1817 – 1889",
    ["Born 1817 in Ireland; died 1889"],
    LEAD_NOTE + " His son Stephen's \"W.\" in the book may come from him.",
    [ai("stephen-l-browne-24-dtf9lb", "Father of Stephen L Browne: Stephen William Browne, 1817–1889")],
    birth=ev("1817", "Ireland", ["online_trees"]), death=ev("1889", None, ["online_trees"]))
put(101, nm("Patience Swanton", "Patience", None, "Swanton", married_surname="Browne"),
    "ancestry_or_public_records_only", "1824 – 1901",
    ["Born about 1824", "Died Oct 1901 in Harvard, Clay County, Nebraska (trees say 1900)",
     "Buried in Inland Cemetery, Clay County, Nebraska"],
    ("Find a Grave links Patience Browne to Stephen as his parent and buries her in Inland, Nebraska, where he is. "
     "Her maiden name Swanton comes from members' trees. Stephen's wife Anna was also a Swanton; they may have been "
     "cousins."),
    [fg(300517019, "Patience Browne, d. Oct 1901 Harvard, Clay Co., NE; Inland Cemetery; parent of Stephen "
                   "Lewellen Browne"),
     ai("stephen-l-browne-24-dtf9lb", "Mother of Stephen L Browne: Patience Swanton, 1824–1900")],
    needs_check=True,
    birth=ev("1824", None, ["online_trees"], qualifier="about"),
    death=ev("1901-10", "Harvard, Clay County, Nebraska", ["findagrave"],
             alternatives=[{"date": "1900", "sources": ["online_trees"]}]),
    burial=ev(None, "Inland Cemetery, Clay County, Nebraska", ["findagrave"]))

update(51, name=nm("Anna May Swanton", "Anna", "May", "Swanton", nickname="Annie", married_surname="Browne"),
       birth=ev("1866-04-24", None, ["record_book"],
                alternatives=[{"date": "1865-03", "place": "Indiana", "sources": ["findagrave"]},
                              {"date": "1865", "sources": ["ancestry_index"]}]),
       burial=ev(None, "White Lake Cemetery, White Lake, Aurora County, South Dakota", ["findagrave"]),
       facts=["Born Apr 24, 1866 per the book; Find a Grave says Mar 1865 in Indiana",
              "Married Stephen Browne in 1882",
              "Died May 1, 1943 in Mitchell, SD; buried at White Lake",
              "Daughter of William Hutchinson Swanton, born in Ireland"],
       father_ahnentafel=102,
       add_sources=[fg(300495513, "Anna May Swanton Browne, Mar 1865 Indiana – 1 May 1943 Mitchell, SD; White "
                                  "Lake Cemetery; father William Hutchinson Swanton")])
people[51]["needs_check"] = True

put(102, nm("William Hutchinson Swanton", "William", "Hutchinson", "Swanton"),
    "ancestry_or_public_records_only", "1820 – 1908",
    ["Born about 1820 in Ireland (trees say Ballydehob, County Cork)", "Naturalized 2 Sep 1880",
     "Died 19 Feb 1908 in Springfield, Clark County, Ohio; buried in Ferncliff Cemetery"],
    "Linked as Anna's father on Find a Grave. The County Cork birthplace is from members' trees only.",
    [fg(65134379, "William Hutchinson Swanton, 1820 Ireland – 19 Feb 1908 Springfield, OH; Ferncliff Cemetery; "
                  "naturalized 2 Sep 1880"),
     ai("william-swanton-24-2sjxt79", "William Swanton, b. abt 1820 Ballydehob, Co. Cork, Ireland")],
    birth=ev("1820", "Ireland", ["findagrave"], qualifier="about"),
    death=ev("1908-02-19", "Springfield, Clark County, Ohio", ["findagrave"]),
    burial=ev(None, "Ferncliff Cemetery, Springfield, Ohio", ["findagrave"]))

# ---------------------------------------------------------------- Dunbar / Close
update(26, birth=ev("1886-04-04", "Aurora County, South Dakota", ["record_book", "ancestry_tree"],
                    alternatives=[{"date": "1886-04-04", "place": "Hanson County, South Dakota",
                                   "sources": ["findagrave"]}]),
       death=ev("1984-02", "Hanson County, South Dakota", ["findagrave"],
                alternatives=[{"date": "1984-02-16", "place": "Mitchell, Davison County, South Dakota",
                               "sources": ["record_book"]}]),
       burial=ev(None, "Green Hill Cemetery, Alexandria, Hanson County, South Dakota", ["findagrave"]),
       marriages=[{"date": "1908-12-23", "place": "White Lake, Aurora County, South Dakota",
                   "spouse_ahnentafel": 27, "sources": ["record_book"],
                   "alternatives": [{"date": "1909-12-23", "sources": ["findagrave"]}]}],
       facts=["Born Apr 4, 1886 (the book says Aurora County, SD; Find a Grave says Hanson County)", "Farmer",
              "Married Mary Louesa Williams on Dec 23 in White Lake, SD: 1908 per the book, 1909 per Find a Grave",
              "Died Feb 1984, aged 97; buried in Green Hill Cemetery, Alexandria, SD"],
       note=("Find a Grave confirms he died in February 1984 at 97, so the book's 1984 is right. Two small "
             "differences remain: his birth county and the marriage year."),
       add_sources=[fg(73577173, "Charles Nelson Dunbar, 4 Apr 1886 Hanson Co., SD – Feb 1984; Green Hill "
                                 "Cemetery, Alexandria; m. 23 Dec 1909; children Joyce and George")])
people[26]["needs_check"] = True

update(27, birth=ev("1885-04-08", "Arthur, Ida County, Iowa", ["record_book"],
                    alternatives=[{"date": "1885-03", "place": "Arthur, Ida County, Iowa", "sources": ["findagrave"]}]),
       burial=ev(None, "Green Hill Cemetery, Alexandria, Hanson County, South Dakota", ["findagrave"]),
       status="book_and_records_agree",
       add_sources=[fg(73577136, "Mary Louisa Williams Dunbar, Mar 1885 Arthur, Ida Co., IA – 4 Oct 1966; daughter "
                                 "of Manley Elias Williams and Louisa Jane Richardson")])
people[27]["display"]["facts"].append("Find a Grave agrees on her parents and death date, and has her birth as Mar 1885")

update(52, status="book_and_records_agree", needs_check=True,
       death=ev("1950-07-17", "Mitchell, South Dakota", ["record_book"],
                alternatives=[{"date": "1950-07-13", "place": "Davison County, South Dakota", "sources": ["findagrave"]}]),
       burial=ev(None, "Old Dunlap Cemetery, Brule County, South Dakota", ["findagrave"]),
       facts=["Born Apr 14, 1854 in Wattsville, Carroll County, Ohio", "Married Feb 14, 1878 in Ohio",
              "Died July 1950 in Davison County, SD: the 17th per the book, the 13th per Find a Grave",
              "Buried in Old Dunlap Cemetery, Brule County, SD"],
       note="Find a Grave matches the book on his birth and parents; only the day of death differs.",
       add_sources=[fg(67823139, "James Henry Dunbar, 14 Apr 1854 Wattsville, OH – 13 Jul 1950 Davison Co., SD; "
                                 "Old Dunlap Cemetery; father George Taylor Dunbar")])

update(53, status="book_and_records_agree", needs_check=True,
       name=nm("Ida Mae Hoobler", "Ida", "Mae", "Hoobler", married_surname="Dunbar",
               also_recorded_as=[{"name": "Ida May Hoobler", "sources": ["findagrave"]}]),
       birth=ev("1859-09-24", "New Martinsville, West Virginia", ["record_book"],
                alternatives=[{"date": "1858-10-24", "place": "New Martinsville, Wetzel County, West Virginia",
                               "sources": ["findagrave"]}]),
       death=ev("1942-10-23", "Mitchell, South Dakota", ["record_book"],
                alternatives=[{"date": "1942-10-23", "place": "White Lake, Aurora County, South Dakota",
                               "sources": ["findagrave"]}]),
       burial=ev(None, "Old Dunlap Cemetery, Brule County, South Dakota", ["findagrave"]),
       facts=["Born in New Martinsville, West Virginia: Sep 24, 1859 per the book, Oct 24, 1858 per Find a Grave",
              "Died Oct 23, 1942; buried in Old Dunlap Cemetery, Brule County, SD"],
       note="Find a Grave links her to her father Alexander Campbell Hoobler. The birth date differs by a year and a month.",
       add_sources=[fg(67823074, "Ida May Hoobler Dunbar, 24 Oct 1858 New Martinsville, WV – 23 Oct 1942 White "
                                 "Lake, SD; father Alexander Campbell Hoobler")])

put(104, nm("George Taylor Dunbar", "George", "Taylor", "Dunbar"), "book_and_records_agree", "1815 – 1892",
    ["Born 17 Apr 1815 in Mercer County, Pennsylvania",
     "Married Catharine (1817–1852) in 1842, then Rachel Close in 1853",
     "Children with Rachel: James Henry (1854), Joseph Close (1855) and Francis Taylor (1858)",
     "Died 15 Mar 1892 in Fox Township, Carroll County, Ohio; buried in Greenbrier-West Union Cemetery"],
    "The book names him; Find a Grave adds his dates and says he was the son of Nicholas Dunbar and Sarah Taylor.",
    [{"source": "record_book", "citation": "Entry in the record book", "page": "p37"},
     fg(226145425, "George Taylor Dunbar, 17 Apr 1815 Mercer Co., PA – 15 Mar 1892 Fox Twp., Carroll Co., OH; "
                   "son of Nicholas Dunbar and Sarah Taylor")],
    birth=ev("1815-04-17", "Mercer County, Pennsylvania", ["findagrave"]),
    death=ev("1892-03-15", "Fox Township, Carroll County, Ohio", ["findagrave"]),
    burial=ev(None, "Greenbrier-West Union Cemetery, Carroll County, Ohio", ["findagrave"]),
    marriages=[{"date": "1853", "spouse_ahnentafel": 105, "sources": ["record_book", "findagrave"]}])

update(105, status="book_and_records_agree",
       birth=ev("1818-09-06", "Salineville(?), Ohio", ["record_book"],
                alternatives=[{"date": "1818-09-06", "place": "Knox Township, Jefferson County, Ohio",
                               "sources": ["findagrave"]}]),
       burial=ev(None, "Old Dunlap Cemetery, Brule County, South Dakota", ["findagrave"]),
       facts=["Born Sep 6, 1818 in Ohio (the book reads \"Salimville\"; Find a Grave says Knox Township, Jefferson County)",
              "Married George Taylor Dunbar in 1853",
              "Died Oct 14, 1894 in Aurora County, SD; buried in Old Dunlap Cemetery, Brule County"],
       note="Find a Grave matches the book's dates exactly.",
       add_sources=[fg(67823414, "Rachel Close Dunbar, 6 Sep 1818 Knox Twp., Jefferson Co., OH – 14 Oct 1894 "
                                 "Aurora Co., SD; parents Joseph Close and Rachel Moffett")])

put(208, nm("Nicholas Dunbar", "Nicholas", None, "Dunbar"), "ancestry_or_public_records_only", "1771 – 1856",
    ["Born 1771", "Died 21 Oct 1856; buried in Dunbar Cemetery, Wattsville, Carroll County, Ohio"],
    "Linked as George Taylor Dunbar's father on Find a Grave. Wattsville is where James Henry Dunbar was born.",
    [fg(226136895, "Nicholas Dunbar, 1771 – 21 Oct 1856, Dunbar Cemetery, Wattsville, Carroll Co., OH")],
    birth=ev("1771", None, ["findagrave"]), death=ev("1856-10-21", None, ["findagrave"]),
    burial=ev(None, "Dunbar Cemetery, Wattsville, Carroll County, Ohio", ["findagrave"]))
put(209, nm("Sarah Taylor", "Sarah", None, "Taylor", married_surname="Dunbar"), "ancestry_or_public_records_only",
    "", ["Mother of George Taylor Dunbar"],
    ("Named in George's Find a Grave biography. The memorial linked to Nicholas as his wife says 1720–1802, which "
     "can't be right for a mother of a son born in 1815."),
    [fg(226145425, "Biography: son of Nicholas Dunbar & Sarah Taylor Dunbar")], needs_check=True)

update(210, status="book_and_records_agree",
       death=ev("1848-01", "Columbiana County, Ohio", ["record_book", "findagrave"],
                note="The book says Jan 31, 1848; Find a Grave notes his funeral expenses were paid that day."),
       burial=ev(None, "Highlandtown Cemetery, Columbiana County, Ohio", ["findagrave"]),
       father_ahnentafel=420, mother_ahnentafel=421,
       facts=["Died January 1848 in Columbiana County, Ohio (the book says Jan 31)",
              "Buried in Highlandtown Cemetery", "Son of Michael Close (Closs) and Hannah Tschumi"],
       note="Find a Grave agrees with the book and adds his parents.",
       add_sources=[fg(256936322, "Joseph Close, d. Jan 1848 Columbiana Co., OH; funeral expenses paid 31 Jan 1848")])

put(211, nm("Rachel Moffett", "Rachel", None, "Moffett", married_surname="Close"),
    "ancestry_or_public_records_only", "d. 1818",
    ["Died 26 Sep 1818 in Jefferson County, Ohio, three weeks after Rachel's birth",
     "Children: William, Susannah, Nancy, James, Rachel, John and Mary J."],
    ("The book's margin names Rachel's mother as \"Mary J.\" Find a Grave instead names Rachel Moffett and lists a "
     "Mary J. Close (Butcher) as one of Rachel's sisters, so the margin note may name the sister. Both versions are "
     "kept until a record settles it."),
    [{"source": "record_book", "citation": "Margin note: \"Mary J.\""},
     fg(256936343, "Rachel Moffett Close, d. 26 Sep 1818 Jefferson Co., OH; children incl. Rachel Close Dunbar and "
                   "Mary J. Close Butcher")],
    needs_check=True,
    death=ev("1818-09-26", "Jefferson County, Ohio", ["findagrave"]))
people[211]["name"]["also_recorded_as"] = [{"name": "Mary J. Close", "sources": ["record_book"]}]

put(420, nm("Michael Close (Closs)", "Michael", None, "Close", also_recorded_as=[{"name": "Michael Closs", "sources": ["findagrave"]}]),
    "ancestry_or_public_records_only", "d. 1812",
    ["Died 1812 in Hanover Township, Beaver County, Pennsylvania; buried in Kings Creek Cemetery"],
    "Linked as Joseph Close's father on Find a Grave.",
    [fg(301092275, "Michael Close (Closs), d. 1812 Hanover Twp., Beaver Co., PA; Kings Creek Cemetery")],
    death=ev("1812", "Hanover Township, Beaver County, Pennsylvania", ["findagrave"]))
put(421, nm("Hannah Christian \"Ann\" Tschumi", "Hannah", "Christian", "Tschumi", nickname="Ann", married_surname="Close"),
    "ancestry_or_public_records_only", "", ["Mother of Joseph Close"],
    "Linked as Joseph Close's mother on Find a Grave. Tschumi is a Swiss surname.",
    [fg(301092323, "Hannah Christian \"Ann\" Tschumi Close (Closs)")])

# ---------------------------------------------------------------- Hoobler / Harlan / Tarleton
update(106, status="book_and_records_agree",
       burial=ev(None, "Scroggsfield Cemetery, Carroll County, Ohio", ["findagrave"]),
       add_sources=[fg(119760157, "Alexander Campbell Hoobler, 13 Feb 1828 Wattsville, OH – 16 Nov 1907; "
                                  "Scroggsfield Cemetery")])
people[106]["display"]["facts"].append("Buried in Scroggsfield Cemetery, Carroll County, Ohio (Find a Grave matches the book's dates)")

update(107, status="book_and_records_agree", needs_check=True,
       birth=ev("1827-04-02", "Steubenville, Jefferson County, Ohio", ["findagrave"],
                alternatives=[{"date": "1827", "sources": ["record_book"]}]),
       death=ev("1901-03-20", "Ohio", ["record_book"],
                alternatives=[{"date": "1901-03-01", "place": "Fox Township, Carroll County, Ohio", "sources": ["findagrave"]}]),
       burial=ev(None, "Scroggsfield Cemetery, Carroll County, Ohio", ["findagrave"]),
       facts=["Born Apr 2, 1827 in Steubenville, Ohio", "Married Alexander Campbell Hoobler on Jan 5, 1851",
              "Died March 1901 in Fox Township, Carroll County, Ohio: the 20th per the book, the 1st per Find a Grave"],
       add_sources=[fg(119760283, "Caroline Udora Harlan Hoobler, 2 Apr 1827 – 1 Mar 1901; born Steubenville, "
                                  "died Fox Twp., Carroll Co.")])

put(212, nm("William Addison Hoobler", "William", "Addison", "Hoobler"), "book_and_records_agree", "1790 – 1874",
    ["Born 25 Oct 1790 in Berks County, Pennsylvania",
     "Died 23 Nov 1874 in Carroll County, Ohio, aged 84; buried in Scroggsfield Cemetery"],
    "The book names him; Find a Grave adds his dates and links him to Alexander and to Mary Spear.",
    [{"source": "record_book", "citation": "Margin note"},
     fg(115457865, "William Hoobler, 25 Oct 1790 Berks Co., PA – 23 Nov 1874 Carroll Co., OH; Scroggsfield Cemetery")],
    birth=ev("1790-10-25", "Berks County, Pennsylvania", ["findagrave"]),
    death=ev("1874-11-23", "Carroll County, Ohio", ["findagrave"]),
    burial=ev(None, "Scroggsfield Cemetery, Carroll County, Ohio", ["findagrave"]))
put(213, nm("Mary Spears", "Mary", None, "Spears", married_surname="Hoobler",
            also_recorded_as=[{"name": "Mary Spear", "sources": ["findagrave"]}]),
    "book_and_records_agree", "1796 – 1867",
    ["Born 10 Dec 1796 in Pennsylvania", "Died 25 Jun 1867 in Ohio; buried in Scroggsfield Cemetery"],
    "The book names her; Find a Grave adds her dates.",
    [{"source": "record_book", "citation": "Margin note"},
     fg(115457913, "Mary Spear Hoobler, 10 Dec 1796 PA – 25 Jun 1867 OH; Scroggsfield Cemetery")],
    birth=ev("1796-12-10", "Pennsylvania", ["findagrave"]), death=ev("1867-06-25", "Ohio", ["findagrave"]),
    burial=ev(None, "Scroggsfield Cemetery, Carroll County, Ohio", ["findagrave"]))

update(214, name=nm("Eli Todd Harlan", "Eli", "Todd", "Harlan",
                    also_recorded_as=[{"name": "Eli T. Harlan", "sources": ["record_book"]}]),
       status="book_and_records_agree",
       facts=["Married Julia Ann Tarleton on June 13, 1816 in Jefferson County, Ohio", "They had 9 or 10 children"],
       note="The \"T.\" is Todd, per Julia's Find a Grave memorial and members' trees. His own grave hasn't been found yet.",
       add_sources=[fg(149934758, "Biography of Julia Ann Tarleton Harlan: wife of Eli Todd Harlan, married "
                                  "June 13, 1816 in Jefferson Co., OH; 9 children")])
update(215, status="book_and_records_agree", father_ahnentafel=430, mother_ahnentafel=431,
       birth=ev("1797-01-11", "Baltimore County, Maryland", ["record_book", "findagrave"]),
       burial=ev(None, "Union Cemetery, Steubenville, Jefferson County, Ohio", ["findagrave"]),
       add_sources=[fg(149934758, "Julia Ann Tarleton Harlan, 11 Jan 1797 Baltimore Co., MD – 21 Jan 1892 "
                                  "Steubenville, OH; Union Cemetery"),
                    ai("julia-ann-tarleton-24-21qtqfp", "Julia Ann Tarleton, parents James Tarlton and Catherine Hillman")])
people[215]["display"]["facts"].append("Buried in Union Cemetery, Steubenville (Find a Grave matches the book exactly)")
put(430, nm("James Tarlton", "James", None, "Tarlton"), "unconfirmed_lead", "b. abt 1760",
    ["Born about 1760 in Maryland"], LEAD_NOTE,
    [ai("james-tarlton-24-16t8kg3", "James Tarlton, b. 1760 Maryland; wife Catherine Hillman")],
    birth=ev("1760", "Maryland", ["online_trees"], qualifier="about"))
put(431, nm("Catherine Hillman", "Catherine", None, "Hillman", married_surname="Tarlton"), "unconfirmed_lead",
    "b. abt 1760", ["Born about 1760"], LEAD_NOTE,
    [ai("julia-ann-tarleton-24-21qtqfp", "Mother of Julia Ann Tarleton: Catherine Hillman, b. 1760")],
    birth=ev("1760", None, ["online_trees"], qualifier="about"))

# ---------------------------------------------------------------- Williams / Richardson
update(54, status="book_and_records_agree", needs_check=True,
       birth=ev("1844-09-27", "Oswego County, New York", ["record_book"],
                alternatives=[{"date": "1844-09-27", "place": "Sterling, Cayuga County, New York", "sources": ["findagrave"]}]),
       burial=ev(None, "White Lake Cemetery, White Lake, SD", ["findagrave"]),
       add_sources=[fg(72170353, "Manley Elias Williams, 27 Sep 1844 Sterling, Cayuga Co., NY – 18 Dec 1932 White "
                                 "Lake, SD; m. 1880")])
people[54]["display"]["facts"].append("Find a Grave matches the dates but gives Sterling, Cayuga County, which borders Oswego County")
update(55, status="book_and_records_agree", needs_check=True,
       birth=ev("1855-05-14", "Janesville, Wisconsin", ["record_book"],
                alternatives=[{"date": "1853-05-14", "place": "Janesville, Rock County, Wisconsin", "sources": ["findagrave"]}]),
       death=ev("1930-06-15", "White Lake, South Dakota", ["record_book"],
                alternatives=[{"date": "1930-06-14", "sources": ["findagrave"]}]),
       facts=["Born May 14 in Janesville, Wisconsin: 1855 per the book, 1853 per Find a Grave",
              "Died June 1930 in White Lake, SD: the 15th per the book, the 14th per Find a Grave"],
       add_sources=[fg(72170484, "Louesa Jane Richardson Williams, 14 May 1853 Janesville, WI – 14 Jun 1930 "
                                 "White Lake, SD; father Royal O. Richardson")])

put(108, nm("Darius Williams", "Darius", None, "Williams"), "book_and_records_agree", "1807 – 1879",
    ["Born 26 Dec 1807 in Smyrna, Chenango County, New York",
     "Married Phebe; children include Manley Elias (1844) and Sarah Marie (1838)",
     "Died 21 Mar 1879 near Independence, Montgomery County, Kansas; buried in Mount Hope Cemetery"],
    ("The book names him. Find a Grave links him as the father of Sarah Marie Williams, whose biography calls her "
     "\"daughter of Darius and Phebe Williams\" and a sister of Manley. Sarah married Royal Richardson after his "
     "first wife died, so Manley married his own sister's stepdaughter."),
    [{"source": "record_book", "citation": "Parents of Manley Elias Williams"},
     fg(30062714, "Darius Williams, 26 Dec 1807 Smyrna, Chenango Co., NY – 21 Mar 1879 Montgomery Co., KS"),
     fg(45613049, "Sarah Marie Williams Richardson (1838–1910): daughter of Darius and Phebe Williams")],
    birth=ev("1807-12-26", "Smyrna, Chenango County, New York", ["findagrave"]),
    death=ev("1879-03-21", "Montgomery County, Kansas", ["findagrave"]),
    burial=ev(None, "Mount Hope Cemetery, Independence, Kansas", ["findagrave"]))
update(109, status="book_and_records_agree",
       note="The book gives Phebe or Melvina. Sarah Marie Williams's Find a Grave biography says Phebe.",
       add_sources=[fg(45613049, "Biography: daughter of Darius and Phebe Williams")])

put(216, nm("Seth Williams", "Seth", None, "Williams"), "ancestry_or_public_records_only", "1768 – 1830",
    ["Born 1768 in Connecticut", "Married Louisa French in 1804, and Mary Stover in 1814",
     "Died 22 Aug 1830 in Granby, Oswego County, New York"],
    ("Linked as Darius's father on Find a Grave. Granby is next to where Manley was born, which fits. Confirm with "
     "the 1810–1830 censuses."),
    [fg(99880758, "Seth Williams, 1768 CT – 22 Aug 1830 Granby, Oswego Co., NY; son of Seth Williams and Mary "
                  "Snow; husband of Louisa French and Mary Stover")],
    birth=ev("1768", "Connecticut", ["findagrave"]),
    death=ev("1830-08-22", "Granby, Oswego County, New York", ["findagrave"]),
    burial=ev(None, "Granby Center Cemetery, Oswego County, New York", ["findagrave"]),
    marriages=[{"date": "1804", "spouse_ahnentafel": 217, "sources": ["findagrave"]}])
put(217, nm("Louisa French", "Louisa", None, "French", married_surname="Williams"),
    "ancestry_or_public_records_only", "1785 – 1813",
    ["Born 1785 in Connecticut", "Died 1813 in Oswego County, New York", "Daughter of Asher French and Anna Carter"],
    "Seth's first wife. Her Find a Grave memorial lists Darius among her children.",
    [fg(99881921, "Louisa French Williams, 1785 CT – 1813 Oswego Co., NY; daughter of Asher French and Anna Carter; "
                  "children Darius, Manly, Arthur, Ina and David")],
    birth=ev("1785", "Connecticut", ["findagrave"]), death=ev("1813", "Oswego County, New York", ["findagrave"]))
put(432, nm("Lt. Seth Williams", "Seth", None, "Williams", prefix="Lt."), "ancestry_or_public_records_only",
    "1746 – 1818",
    ["Christened 23 Nov 1746 in Raynham, Bristol County, Massachusetts",
     "Revolutionary War soldier in the Massachusetts regiments",
     "Married Mary Snow; nine or ten children",
     "Died 18 Oct 1818 in Pomfret, Windham County, Connecticut"],
    ("From his Find a Grave memorial. A Revolutionary War ancestor would qualify you for the Sons of the American "
     "Revolution, but they'll want each generation proven with records first."),
    [fg(68886209, "Lt. Seth Williams, chr. 23 Nov 1746 Raynham, MA – 18 Oct 1818 Pomfret, CT; Revolutionary War; "
                  "son of Nathaniel Williams and Mary Atherton")],
    birth=ev("1746-11-23", "Raynham, Bristol County, Massachusetts", ["findagrave"], note="Christening date"),
    death=ev("1818-10-18", "Pomfret, Windham County, Connecticut", ["findagrave"]),
    burial=ev(None, "Bruce Cemetery, Pomfret, Connecticut", ["findagrave"]),
    military="Revolutionary War, Massachusetts regiments")
put(433, nm("Mary Snow", "Mary", None, "Snow", married_surname="Williams"), "ancestry_or_public_records_only",
    "1747 – 1818", ["Born 7 Jul 1747 in Raynham, Massachusetts", "Died 24 Oct 1818 in Pomfret, Connecticut"],
    "From her Find a Grave memorial, linked to Seth and to their son Seth.",
    [fg(68886914, "Mary Snow Williams, 7 Jul 1747 Raynham, MA – 24 Oct 1818 Pomfret, CT")],
    birth=ev("1747-07-07", "Raynham, Bristol County, Massachusetts", ["findagrave"]),
    death=ev("1818-10-24", "Pomfret, Windham County, Connecticut", ["findagrave"]))
put(864, nm("Nathaniel Williams", "Nathaniel", None, "Williams"), "unconfirmed_lead", "", ["Of Raynham, Massachusetts"],
    "Named only in Lt. Seth Williams's Find a Grave biography. Raynham's town records would confirm him.",
    [fg(68886209, "Biography: Seth was the son of Nathaniel Williams and Mary Atherton")])
put(865, nm("Mary Atherton", "Mary", None, "Atherton", married_surname="Williams"), "unconfirmed_lead", "", [],
    "Named only in Lt. Seth Williams's Find a Grave biography.",
    [fg(68886209, "Biography: Seth was the son of Nathaniel Williams and Mary Atherton")])
put(434, nm("Asher French", "Asher", None, "French"), "unconfirmed_lead", "", [],
    "Named only in Louisa French's Find a Grave biography.",
    [fg(99881921, "Biography: daughter of Asher French and Anna Carter")])
put(435, nm("Anna Carter", "Anna", None, "Carter", married_surname="French"), "unconfirmed_lead", "", [],
    "Named only in Louisa French's Find a Grave biography.",
    [fg(99881921, "Biography: daughter of Asher French and Anna Carter")])

put(110, nm("Royal Olin Richardson", "Royal", "Olin", "Richardson",
            also_recorded_as=[{"name": "Royal O. Richardson", "sources": ["findagrave"]}]),
    "book_and_records_agree", "1828 – 1901",
    ["Born 27 May 1828 in New York", "First married Susan, who died between 1860 and 1862 in Wisconsin",
     "Married Sarah Marie Williams, Manley's sister, on 5 Oct 1862 in Rock County, Wisconsin",
     "Died 5 Dec 1901 in Ida County, Iowa; buried in Ida Grove Cemetery"],
    "The book names him; his Find a Grave biography names Louisa Jane as his daughter by his first wife Susan.",
    [{"source": "record_book", "citation": "Parents of Louesa Jane Richardson"},
     fg(45613030, "Royal O. Richardson, 27 May 1828 NY – 5 Dec 1901 Ida Co., IA; first wife Susan (1836–c.1861); "
                  "second wife Sarah Marie Williams (m. 1862)")],
    birth=ev("1828-05-27", "New York", ["findagrave"]),
    death=ev("1901-12-05", "Ida County, Iowa", ["findagrave"]),
    burial=ev(None, "Ida Grove Cemetery, Ida Grove, Iowa", ["findagrave"]))
update(111, status="book_and_records_agree",
       birth=ev("1836", None, ["findagrave"]),
       death=ev(None, "Wisconsin", ["findagrave"], date_text="between 1860 and 1862"),
       facts=["Born about 1836", "Died between 1860 and 1862 in Wisconsin", "Children Louisa Jane (1853) and John R. (1857)"],
       note="The book gives her surname as Carey; Royal's Find a Grave biography confirms a first wife Susan.",
       add_sources=[fg(45613030, "Biography: Royal married first Susan, 1836 – between 1860 and 1862 in WI")])

# ---------------------------------------------------------------- Wright / Tuton / Carlton
update(14, status="book_and_records_agree",
       burial=ev(None, "Park Cemetery, Marquette, Michigan", ["findagrave"]),
       add_sources=[fg(200063414, "Jesse Lee Wright, 24 Oct 1907 – 14 Apr 1991, Park Cemetery, Marquette")])
people[14]["needs_check"] = False
people[14]["note"] = ("Find a Grave agrees with the book on Oct 24, 1907, so your Ancestry tree's 1908 is the outlier. "
                      "Change it in the app.")
update(15, status="book_and_records_agree",
       burial=ev(None, "Park Cemetery, Marquette, Michigan", ["findagrave"]),
       add_sources=[fg(200063473, "Albertha R Gauthier Wright, 30 May 1910 – 16 Oct 1994, Park Cemetery, Marquette; "
                                  "parents Julius Gauthier and Anna DesJardins")])

update(28, name=nm("William J. Wright", "William", "J.", "Wright"), status="book_and_records_agree",
       birth=ev("1856-10-16", "Cisco, Eastland County, Texas", ["record_book", "ancestry_index"]),
       death=ev("1933-10-02", "Albuquerque, Bernalillo County, New Mexico", ["online_trees"]),
       summary="1856 – 1933",
       facts=["Born Oct 16, 1856 in Texas (the book says Burnet or Cisco; members' trees say Cisco)",
              "Married Crissie Temperance \"Tempie\" Carlton",
              "Died Oct 2, 1933 in Albuquerque, New Mexico (members' trees)"],
       note=("Members' trees have a William J. Wright born the same day as the book's William, son of Robert "
             "Adolphus Wright and Ann W. Tuton, so the match is strong. His death date comes from those trees only."),
       add_sources=[ai("william-j-wright-24-1rmq87", "William J. Wright, b. 16 Oct 1856 Cisco, Eastland, TX, d. "
                       "2 Oct 1933 Albuquerque, NM; parents Robert Adolphus Wright and Ann W. Tuton; wife Crissie "
                       "Temperance \"Tempie\" Carlton")])

put(29, nm("Crissie Temperance \"Tempie\" Carlton", "Crissie", "Temperance", "Carlton", nickname="Tempie",
           married_surname="Wright", also_recorded_as=[{"name": "Christine Carlson", "sources": ["record_book"]}]),
    "book_and_records_agree", "1886 – 1952",
    ["Born 4 Feb 1886 in Cisco, Eastland County, Texas", "Married William J. Wright",
     "Died 28 Apr 1952 in Oroville, Butte County, California",
     "The book calls her Christine Carlson"],
    ("The book's \"Christine Carlson, born in Texas\" is almost certainly Crissie Carlton, William J. Wright's wife in "
     "members' trees. Her dates come from those trees only, and she'd have been 30 years younger than William, so "
     "check whether she was his second wife."),
    [{"source": "record_book", "citation": "Entry in the record book: Christine Carlson, born in Texas"},
     ai("crissie-temperance-tempie-carlton-24-1988pt", "Crissie Temperance \"Tempie\" Carlton, b. 4 Feb 1886 Cisco, "
        "TX, d. 28 Apr 1952 Oroville, CA; parents Jerry W Carlton and Harriet Amanie \"Amy\" Turknett; married "
        "William J. Wright")],
    needs_check=True,
    birth=ev("1886-02-04", "Cisco, Eastland County, Texas", ["online_trees"]),
    death=ev("1952-04-28", "Oroville, Butte County, California", ["online_trees"]))
put(58, nm("Jerry W Carlton", "Jerry", "W", "Carlton"), "unconfirmed_lead", "1855 – ?",
    ["Born 1855 in Alabama", "Trees give his death as 1892 or 1910, in Oklahoma"], LEAD_NOTE,
    [ai("crissie-temperance-tempie-carlton-24-1988pt", "Father of Crissie Carlton: Jerry W Carlton, 1855–1910"),
     ai("jerry-carlton-24-ht09gl", "Jerry Carlton, b. 1855 AL, d. 1892 OK; parents Blake Carlton and Mary Warren")],
    needs_check=True, birth=ev("1855", "Alabama", ["online_trees"]))
put(59, nm("Harriet Amanda \"Amy\" Turknett", "Harriet", "Amanda", "Turknett", nickname="Amy", married_surname="Carlton"),
    "unconfirmed_lead", "1855 – 1927", ["Born 1855; died 1927"], LEAD_NOTE,
    [ai("crissie-temperance-tempie-carlton-24-1988pt", "Mother of Crissie Carlton: Harriet Amanie \"Amy\" Turknett, 1855–1927")],
    birth=ev("1855", None, ["online_trees"]), death=ev("1927", None, ["online_trees"]))

update(56, status="book_and_records_agree",
       birth=ev("1829-03-12", "Monroe, Lowndes County, Mississippi", ["record_book", "ancestry_index"]),
       death=ev("1867-07-28", "Guadalupe County, Texas", ["online_trees"]),
       summary="1829 – 1867",
       facts=["Born Mar 12, 1829 in Monroe, Lowndes County, Mississippi", "Married Ann W. Tuton; 9 children",
              "Died July 28, 1867 in Guadalupe County, Texas (members' trees)"],
       note="Members' trees match the book's birth date exactly and add his death and parents.",
       add_sources=[ai("robert-adolphus-wright-24-1988px", "Robert Adolphus Wright, b. 12 Mar 1829 Monroe, Lowndes "
                       "Co., MS, d. 28 Jul 1867 Guadalupe Co., TX; parents William G. Wright and Mary B Murphy; "
                       "wife Ann W. Tuton")])
update(57, status="book_and_records_agree",
       birth=ev("1830-11", "Cumberland County, North Carolina", ["online_trees"]),
       death=ev("1916-02-08", "Llano, Llano County, Texas", ["online_trees"]),
       summary="1830 – 1916",
       facts=["Born November 1830 in Cumberland County, North Carolina", "Married Robert Adolphus Wright",
              "Died Feb 8, 1916 in Llano, Texas (members' trees)"],
       note="The book names her; her dates and parents come from members' trees. A Tuton family is buried in Llano.",
       add_sources=[ai("ann-w-tuton-24-1988pz", "Ann W. Tuton, b. Nov 1830 Cumberland Co., NC, d. 8 Feb 1916 Llano, "
                       "TX; parents Charles A Tuton and Rebecca Edwards")])

put(112, nm("William G. Wright", "William", "G.", "Wright"), "unconfirmed_lead", "1802 – 1860",
    ["Born 9 Nov 1802 in York County, South Carolina", "Married Mary B Murphy, then Telitha Jane Covington",
     "Died 1860 in Clinton, DeWitt County, Texas"], LEAD_NOTE,
    [ai("william-g-wright-24-2cbkst3", "William G. Wright, b. 9 Nov 1802 York, SC, d. 1860 Clinton, DeWitt Co., TX; "
        "parents Samuel Wright and Patience Coleman Glenn")],
    birth=ev("1802-11-09", "York County, South Carolina", ["online_trees"]),
    death=ev("1860", "Clinton, DeWitt County, Texas", ["online_trees"]))
put(113, nm("Mary B Murphy", "Mary", "B", "Murphy", married_surname="Wright"), "unconfirmed_lead", "1804 – 1849",
    ["Born 1804; died 1849"], LEAD_NOTE,
    [ai("robert-adolphus-wright-24-1988px", "Mother of Robert Adolphus Wright: Mary B Murphy, 1804–1849")],
    birth=ev("1804", None, ["online_trees"]), death=ev("1849", None, ["online_trees"]))
put(114, nm("Charles A Tuton", "Charles", "A", "Tuton"), "unconfirmed_lead", "1808 – 1851",
    ["Born 1808 in North Carolina", "Died 1851 in DeWitt County, Texas"], LEAD_NOTE,
    [ai("charles-a-tuton-24-2190txp", "Charles A Tuton, b. 1808 NC, d. 1851 DeWitt Co., TX; parents William M "
        "Tuten and Susanna Love; wife Rebecca Edwards")],
    birth=ev("1808", "North Carolina", ["online_trees"]), death=ev("1851", "DeWitt County, Texas", ["online_trees"]))
put(115, nm("Rebecca Edwards", "Rebecca", None, "Edwards", married_surname="Tuton"), "unconfirmed_lead",
    "1809 – 1880", ["Born 1809; died 1880"], LEAD_NOTE,
    [ai("ann-w-tuton-24-1988pz", "Mother of Ann W. Tuton: Rebecca Edwards, 1809–1880")],
    birth=ev("1809", None, ["online_trees"]), death=ev("1880", None, ["online_trees"]))
put(224, nm("Samuel Wright", "Samuel", None, "Wright"), "unconfirmed_lead", "1774 – 1809",
    ["Born 1 Oct 1774 in Cumberland County, Virginia", "Died 6 Jan 1809 in Laurens County, South Carolina"], LEAD_NOTE,
    [ai("samuel-wright-24-1jwp9jz", "Samuel Wright, b. 1 Oct 1774 Cumberland Co., VA, d. 6 Jan 1809 Laurens Co., "
        "SC; parents Thomas Wright and Elizabeth McGehee; wife Patience Coleman Glenn")],
    birth=ev("1774-10-01", "Cumberland County, Virginia", ["online_trees"]),
    death=ev("1809-01-06", "Laurens County, South Carolina", ["online_trees"]))
put(225, nm("Patience Coleman Glenn", "Patience", "Coleman", "Glenn", married_surname="Wright"), "unconfirmed_lead",
    "1772 – 1828", ["Born 1772 in Cumberland County, Virginia", "Died 1828"], LEAD_NOTE,
    [ai("patience-coleman-glenn-24-2qcltcg", "Patience Coleman Glenn, b. 1772 Cumberland, VA; parents William "
        "Glenn and Sallie \"Frances\" Harris")],
    birth=ev("1772", "Cumberland County, Virginia", ["online_trees"]), death=ev("1828", None, ["online_trees"]))
put(228, nm("William M Tuten", "William", "M", "Tuten"), "unconfirmed_lead", "1752 – 1815", ["Born 1752; died 1815"],
    LEAD_NOTE, [ai("charles-a-tuton-24-2190txp", "Father of Charles A Tuton: William M Tuten, 1752–1815")],
    birth=ev("1752", None, ["online_trees"]), death=ev("1815", None, ["online_trees"]))
put(229, nm("Susanna Love", "Susanna", None, "Love", married_surname="Tuten"), "unconfirmed_lead", "1760 – 1811",
    ["Born 1760; died 1811"], LEAD_NOTE,
    [ai("charles-a-tuton-24-2190txp", "Mother of Charles A Tuton: Susanna Love, 1760–1811")],
    birth=ev("1760", None, ["online_trees"]), death=ev("1811", None, ["online_trees"]))
put(448, nm("Thomas Wright", "Thomas", None, "Wright"), "unconfirmed_lead", "abt 1740 – 1790",
    ["Born about 1740; died 1790"], LEAD_NOTE,
    [ai("samuel-wright-24-1jwp9jz", "Father of Samuel Wright: Thomas Wright, 1740–1790")],
    birth=ev("1740", None, ["online_trees"], qualifier="about"), death=ev("1790", None, ["online_trees"]))
put(449, nm("Elizabeth McGehee", "Elizabeth", None, "McGehee", married_surname="Wright"), "unconfirmed_lead",
    "abt 1740 – 1821", ["Born about 1740; died 1821"], LEAD_NOTE,
    [ai("samuel-wright-24-1jwp9jz", "Mother of Samuel Wright: Elizabeth McGehee, 1740–1821")],
    birth=ev("1740", None, ["online_trees"], qualifier="about"), death=ev("1821", None, ["online_trees"]))
put(450, nm("William Glenn", "William", None, "Glenn"), "unconfirmed_lead", "1746 – 1820", ["Born 1746; died 1820"],
    LEAD_NOTE, [ai("patience-coleman-glenn-24-2qcltcg", "Father of Patience Coleman Glenn: William Glenn, 1746–1820")],
    birth=ev("1746", None, ["online_trees"]), death=ev("1820", None, ["online_trees"]))
put(451, nm("Sallie \"Frances\" Harris", "Sallie", None, "Harris", married_surname="Glenn"), "unconfirmed_lead",
    "1750 – 1796", ["Born 1750; died 1796"], LEAD_NOTE,
    [ai("patience-coleman-glenn-24-2qcltcg", "Mother of Patience Coleman Glenn: Sallie \"Frances\" Harris, 1750–1796")],
    birth=ev("1750", None, ["online_trees"]), death=ev("1796", None, ["online_trees"]))

# ---------------------------------------------------------------- Gauthier
update(30, name=nm("Julius Gauthier", "Julius", None, "Gauthier",
                   also_recorded_as=[{"name": "Jules Gauthier", "sources": ["findagrave"]}]),
       status="book_and_records_agree", needs_check=True,
       birth=ev("1867", "French Canada", ["record_book"], qualifier="about",
                alternatives=[{"date": "1868-03-02", "place": "Saint-Jérôme, Laurentides, Québec", "sources": ["findagrave"]}]),
       death=ev("1943-12-20", "Marquette, Michigan", ["findagrave"],
                alternatives=[{"date": "1944", "sources": ["findagrave"], "note": "A second, duplicate memorial says 1869–1944"}]),
       burial=ev(None, "Holy Cross Cemetery, Trowbridge Park, Marquette County, Michigan", ["findagrave"]),
       marriages=[{"date": "1897", "qualifier": "about", "spouse_ahnentafel": 31, "sources": ["record_book"],
                   "alternatives": [{"date": "1896", "sources": ["findagrave"]}]}],
       summary="1868 – 1943",
       facts=["Born 2 Mar 1868 in Saint-Jérôme, Québec, per Find a Grave (the book says about 1867, French Canada)",
              "Worked for the railroad", "Married Anna DesJardins in 1896 (the book says about 1897)",
              "Died 20 Dec 1943 in Marquette; buried in Holy Cross Cemetery"],
       note=("Find a Grave has two memorials for him in the same cemetery: \"Jules Gauthier\" (1868–1943) and "
             "\"Julius Gauthier\" (1869–1944). The Jules one has the full dates. Saint-Jérôme's parish register, in "
             "the Drouin Collection, should have his baptism and his parents' names."),
       add_sources=[fg(148604456, "Jules Gauthier, 2 Mar 1868 Saint-Jérôme, QC – 20 Dec 1943 Marquette, MI; Holy "
                                  "Cross Cemetery; m. 1896 Anna DesJardins"),
                    fg(147690786, "Julius Gauthier, 1869–1944, Holy Cross Cemetery (duplicate)")])
update(31, name=nm("Anna DesJardins", "Anna", None, "DesJardins", married_surname="Gauthier",
                   given_alternatives=["Hannah"]),
       status="book_and_records_agree",
       birth=ev("1873", "Québec, Canada", ["findagrave"],
                alternatives=[{"date": "1875", "qualifier": "about", "place": "French Canada", "sources": ["record_book"]}]),
       death=ev("1955", None, ["findagrave"]),
       burial=ev(None, "Holy Cross Cemetery, Trowbridge Park, Marquette County, Michigan", ["findagrave"]),
       summary="1873 – 1955",
       facts=["Born 1873 in Québec (the book says about 1875)", "Ran a grocery store",
              "Children included Irene, Albertha, Albert Napoleon, Edward Clarence and Bernadette",
              "Died 1955; buried in Holy Cross Cemetery, Marquette"],
       add_sources=[fg(147690626, "Anna DesJardins Gauthier, 1873 Québec – 1955; Holy Cross Cemetery; spouse Jules "
                                  "Gauthier (m. 1896)")])

# ---------------------------------------------------------------- parent links, open slots, save
for a, p in people.items():
    for key, val in (("father_ahnentafel", 2 * a), ("mother_ahnentafel", 2 * a + 1)):
        p[key] = val if val in people else None
    p["generation"] = int(math.log2(a))
    if a > 1:
        p["relationship_to_matthew"] = rel(a) if a > 3 else p.get("relationship_to_matthew")

d["open_slots"] = [o for o in d["open_slots"] if o["ahnentafel"] not in people]
d["people"] = [people[a] for a in sorted(people, key=lambda a: (int(math.log2(a)), a))]
d["generated"] = "2026-12-02"
DATA.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(f"{len(people)} people")
