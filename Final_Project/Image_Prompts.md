# Промпти та походження зображень

Усі 13 нових пейзажів фактично створено 12.12.2026 вбудованим інструментом OpenAI `image_gen`, режим `photorealistic-natural`. Оригінали PNG мають пропорцію 3:2 і розмір 1536 × 1024 px. Для сайту кожен файл конвертовано в WebP 640 × 426 та 1200 × 800 px, `quality=80`, `method=6`, алгоритм LANCZOS. Точні SHA-256 оригіналів, шляхи і розміри кінцевих файлів збережено в [Documentation/image_manifest.json](Documentation/image_manifest.json). На сайті зображення позначені як художні ШІ-ілюстрації, а не документальні фотографії конкретних місць.

Кожен запит додатково містив умови: природне освітлення, реалістичні текстури, просторий кадр, без тексту, логотипів і водяних знаків. Специфікації нижче відповідають фактичним запитам генерації.

| Файл (префікс; 640/1200.webp) | Місце | Промпт / ключові умови |
|---|---|---|
| `route-hoverla` | Картка Говерли | Premium editorial landscape, hiking path ascending toward Mount Hoverla, distant high ridgelines, green slopes, two tiny backpackers for scale, early morning light, 3:2. |
| `route-borzhava` | Картка Боржави | Borzhava, broad green alpine meadows and rolling ridges in late spring, winding footpath, soft afternoon light, 3:2. |
| `route-synevyr` | Картка Синевиру | Lake Synevyr framed by dense dark green conifers, still clear water, mist lifting in early morning, 3:2. |
| `route-shypit` | Картка Шипота | Shypit waterfall cascading over mossy tiers in lush beech and conifer forest, filtered daylight, visible moving water, 3:2. |
| `route-pip-ivan` | Картка Піп Івана | Pip Ivan ridge with a small distant historic stone observatory silhouette, alpine grass, clear-weather sky, morning light, 3:2. |
| `slider-hoverla` | Слайд 1 | High grassy ascent toward Hoverla from behind a small hiker with trekking poles, layered peaks, golden morning light, 3:2. |
| `slider-borzhava` | Слайд 2 | Borzhava ridge panorama from high vantage point, immense green polonyna meadows, soft mountain waves, late afternoon sun, 3:2. |
| `slider-synevyr` | Слайд 3 | Lake Synevyr from a forest overlook, deep blue-green water, dense conifers and misty slopes, soft overcast morning, 3:2. |
| `slider-pip-ivan` | Слайд 4 | Pip Ivan ridge with small historic stone observatory on distant peak, green alpine terrain, tiny hikers, summer late morning, 3:2. |
| `slider-shypit` | Слайд 5 | Shypit waterfall, close view of white cascading water over mossy rock in green gorge, filtered daylight and spray, 3:2. |
| `gallery-sunrise` | Галерея 1, OG | Sunrise above layered forested Carpathian ridges, mist in valleys, warm rays, vast quiet atmosphere, 3:2. |
| `gallery-camp` | Галерея 2 | Responsible small hiking camp on an allowed grassy mountain campsite, two tents, backpacks, distant green ridges, blue hour, no fire or litter, 3:2. |
| `gallery-forest` | Галерея 3 | Winding footpath through lush Carpathian beech and spruce forest, dappled sun, mossy stones, deep atmosphere, 3:2. |

Головну брендовану 3D-ілюстрацію з попередніх лабораторних збережено. Наявне відео з водяним знаком DeeVid AI також залишено без приховування знака: нове оригінальне відео не створювалося.
