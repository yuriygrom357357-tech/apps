# Срібний острів: концепт нового сайту

Перегляд концепту. Офіційний сайт театру: https://sriblostriv.com.ua/

`index.html` – готовий сайт одним файлом. Щоб змінити його, правте `source/src`, далі:

    cd source && npm install && python3 build.py && cp sribnyi-ostriv.html ../index.html

Дані вистав і статей лежать у `source/src/data.js`.

Фото: Микола Леонтович і Карло Гольдоні (гравюра Г. Цумпе) – суспільне надбання; інтер'єр театру імені Лесі Українки – Vi Ko, CC BY-SA 4.0, кадровано. Усе з Wikimedia Commons.

Шрифти (ліцензія OFL): Great Vibes, Cormorant Infant, Forum, Commissioner. `img/pen-cyr.woff` – Great Vibes зі збільшеним відступом після літери «С».

Сцена й шість афіш – власні 3D-рендери (Blender), код у `source/render/s.py`: `python3 s.py aladdin 900 56`.
