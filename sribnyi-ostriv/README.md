# Срібний острів: концепт нового сайту

Перегляд концепту. Офіційний сайт театру: https://sriblostriv.com.ua/

`index.html` – готовий сайт одним файлом. Щоб змінити його, правте `source/src`, далі:

    cd source && npm install && python3 build.py && cp sribnyi-ostriv.html ../index.html

Дані вистав і статей лежать у `source/src/data.js`.

Фото: Микола Леонтович і Карло Гольдоні (гравюра Г. Цумпе) – суспільне надбання; інтер'єр театру імені Лесі Українки – Vi Ko, CC BY-SA 4.0, кадровано. Усе з Wikimedia Commons.

Шрифти (ліцензія OFL): Great Vibes, Cormorant Infant, Forum, Commissioner. `img/pen-cyr.woff` – Great Vibes зі збільшеним відступом після літери «С».

Сцена – шейдер `source/src/curtain.js`: нічний острів і бордовий оксамит. Афіші тимчасові: класичний живопис у суспільному надбанні (Вікісховище), автори й назви у `PAINT` в `source/src/art.js`. Їх замінять фото вистав від театру.

Журнал: статті в `source/src/articles.js`, фото в `media/`, гортання в `source/src/magazine.js`. Майстерня (`#/craft`) – матеріали з `sec:'craft'`. Пропозиції робота – `robot/`, формат описано в `robot/README.md`.
