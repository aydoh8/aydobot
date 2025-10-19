import pywikibot
import re
site = pywikibot.Site('en', 'wikipedia')

def checkPage(page):
    oldText = page.text

    # Check whether the page has the {{bots}} or {{nobots}} template
    if re.search("{{(?:no)?bots}}", oldText, re.I) != None:
        print(f"{pageName}: This page contains the {{bots}} tag and will not be edited. Ignored.")
        return None

    isDmy = False
    dmy = re.search("{{use dmy dates", page.text, re.I)
    if dmy != None:
        isDmy = True

    isMdy = False
    mdy = re.search("{{use mdy dates", page.text, re.I)
    if mdy != None:
        isMdy = True

    def replaceInText(v, w):
        if w == True:
            s = v.span()[0]
            e = v.span()[1]
            a = page.text[s:e]
            start = page.text[0:s]
            end = page.text[e:]
            d = a[re.search("[0-9]{1,2}", a).span()[0]:re.search("[0-9]{1,2}", a).span()[1]]
            m = a[re.search("January|February|March|April|May|June|July|August|September|October|November|December", a, re.I).span()[0]:re.search("January|February|March|April|May|June|July|August|September|October|November|December", a, re.I).span()[1]]
            m = m.capitalize()
            result = f"{d} {m}"
            if result == "6 January": #Hardcode to avoid January 6 (Capitol attack) which is known as the "January 6 attack" regardless
                result = "January 6" # Turns it back to January 6 (does nothing essentially)
            z = f"{start}{result}{end}"
            page.text = z
        else:
            s = v.span()[0]
            e = v.span()[1]
            a = page.text[s:e]
            start = page.text[0:s]
            end = page.text[e:]
            d = a[re.search("[0-9]{1,2}", a).span()[0]:re.search("[0-9]{1,2}", a).span()[1]]
            m = a[re.search("January|February|March|April|May|June|July|August|September|October|November|December", a, re.I).span()[0]:re.search("January|February|March|April|May|June|July|August|September|October|November|December", a, re.I).span()[1]]
            m = m.capitalize()
            if re.search(" [0-9]", page.text[e:e+2]) != None:
                result = f"{m} {d},"
            else:
                result = f"{m} {d}"
            z = f"{start}{result}{end}"
            page.text = z

    def replaceInTemplate(v, w):
        if w == True:
            s = v.span()[0]
            e = v.span()[1]
            f = page.text[s:e]
            if re.search("mf=", f, re.I) != None:
                page.text = page.text.replace("mf", "df")
            else:
                page.text = page.text.replace(f, f[0:-2] + "|df=y}}")
        else:
            s = v.span()[0]
            e = v.span()[1]
            f = page.text[s:e]
            if re.search("df=y[^e]", f, re.I) != None:
                page.text = page.text.replace("|df=y", "")
            if re.search("df=yes", f, re.I) != None:
                page.text = page.text.replace("|df=yes", "")
            else:
                page.text = page.text.replace(f, f[0:-2] + "|df=y}}")

    def useDmy():
        o = re.search("(?:January|February|March|April|May|June|July|August|September|October|November|December) [0-9]{1,2}[^0-9|.|{]", page.text, re.I)
        p = re.search("{{( )?(?:(?:bir|dea)th|start|end) (?:year|date)(?: and age)?(?:\\|[0-9]{1,4}(?:\\|(?:[0-9]{1,2})){2}){1,2}(?:\\|mf=y(?:es)?)?}}", page.text, re.I)
        if o != None:
            replaceInText(o, True)
        if p != None:
            replaceInTemplate(p, True)
        if o == None and p == None:
            return False
        return True

    def useMdy():
        o = re.search("[0-9]{1,2} (?:January|February|March|April|May|June|July|August|September|October|November|December)", page.text, re.I)
        p = re.search("{{( )?(?:(?:bir|dea)th|start|end) (?:year|date)(?: and age)?(?:\\|[0-9]{1,4}(?:\\|(?:[0-9]{1,2})){2}){1,2}\\|df=y(?:es)?}}", page.text, re.I)
        if o != None:
            replaceInText(o, False)
        if p != None:
            replaceInTemplate(p, False)
        if o == None and p == None:
            return False
        return True

    # The actual doing stuff
    if isDmy == False and isMdy == False:
        print(f"{pageName}: Date style not specified. Ignored.")
        return None
    elif isDmy == True and isMdy == True:
        print(f"{pageName}: More than one date style tag found. Ignored.")
        return None
    elif isDmy == True:
        check = True
        while check == True:
            check = useDmy()
        else:
            if page.text != oldText:
                #print(f"{page.text}\n----------------\n")
                page.save("Correcting date(s) to use DMY format ([[User:AydoBot/Tasks|Task 1]])")
            else:
                print(f"{pageName}: No dates replaced")
    else:
        check = True
        while check == True:
            check = useMdy()
        else:
            if page.text != oldText:
                #print(f"{page.text}\n----------------\n")
                page.save("Correcting date(s) to use MDY format ([[User:AydoBot/Tasks|Task 1]])")
            else:
                print(f"{pageName}: No dates replaced")
    print("----------------")

for i in pywikibot.pagegenerators.RandomPageGenerator(site=site, namespaces=[0]):
    checkPage(i)
