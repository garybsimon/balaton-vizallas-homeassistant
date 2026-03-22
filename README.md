# Balaton Water - Home Assistant Component

Ez egy Home Assistant egyéni integráció (Custom Component), amellyel a Balaton **vízállását** (cm) a [vizugy.hu](https://www.vizugy.hu) oldalról, a **vízhőmérsékletét** (°C) pedig az [idokep.hu](https://idokep.hu) oldalról lehet nyomon követni.
Ez a kiegészítő a "fustom/balaton-water-temperature-home-assistant" projekt továbbfejlesztett változata.

## Szenzorok

Az integráció a következő szenzorokat hozza létre:
- `sensor.<name>_water_level` (pl. `sensor.balaton_water_level`)
- `sensor.<name>_water_temperature` (pl. `sensor.balaton_water_temperature`)

## Telepítés

### HACS-en keresztül (Ajánlott)
1. Nyisd meg a HACS-t a Home Assistant-ban.
2. A jobb felső sarokban a menüben válaszd a **Custom repositories** lehetőséget.
3. Add meg a repository URL-jét, és a típusnál válaszd az **Integration**-t.
4. Keresd meg a **Balaton Water** integrációt a listában és telepítsd.
5. Indítsd újra a Home Assistant-t.

### Manuális telepítés
1. Töltsd le ennek a repository-nak a tartalmát (pl. a zöld "Code" gombra, majd "Download ZIP"-re kattintva).
2. Másold be a `custom_components/balaton_water` mappát a Home Assistant beállítások (`/config`) alatti `custom_components` könyvtárba. (Ha nincs ilyen mappa, hozd létre).
3. Indítsd újra a Home Assistant-t.

## Beállítás (configuration.yaml)

A Home Assistant konfigurációs fájljába (`configuration.yaml`) add hozzá a következő sorokat:

```yaml
sensor:
  - platform: balaton_water
    name: Balaton
```

A `name` paraméter megváltoztatható, ha más névvel (%name%_water_level) szeretnéd látni a szenzort. A Home Assistant újraindítása után a szenzorok automatikusan frissíteni fognak 30 percenként.

## Fejlesztői Megjegyzések
- Az integráció "cloud polling" elven működik, ne frissítsd túl gyakran (az alapértelmezett 30 perc megfelelő és kíméletes az adatszolgáltatók szervereivel).
- A vízhőmérsékletnél az integráció a json formátumból szűri ki az összes Balaton nevű vagy elhelyezkedésű idokep mérőállomást, és azok átlagát adja vissza.
