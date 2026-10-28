import re

with open('reports/infotech_master_report_latest.html', 'r', encoding='utf-8') as f:
    html = f.read()

images = re.findall(r'src=["\']([^"\']+\.png)["\']', html)
images += re.findall(r'href=["\']([^"\']+\.png)["\']', html)
unique_images = sorted(list(set(images)))
print("Total unique images in report:", len(unique_images))
for img in unique_images:
    print(img)

