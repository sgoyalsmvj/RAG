def chunk(filename,size=800,overlap=100):
    text = ""
    with open(filename,encoding="utf-8") as f:
        text = f.read()
    out,i = [],0
    while i< len(text):
        out.append(text[i:i+size])
        i+=size-overlap
    return out



