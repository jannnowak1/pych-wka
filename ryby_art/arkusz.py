import sys,glob; from PIL import Image
ids=sys.argv[2:]; o=Image.new('RGB',(2048,((len(ids)+1)//2)*560),'#7d9096'); 
for n,i in enumerate(ids):
    a=Image.open(f'dane/ryby/{i}.webp').convert('RGBA'); o.paste(a,((n%2)*1024,(n//2)*560+max(0,(560-a.height)//2)),a)
o.save(sys.argv[1])
