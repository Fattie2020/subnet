"""
book_map.py — write the book as one map page. Runs on the admin's computer, called by tree.py.

In:  the contacts that tree.py puts in the book, each with its row of plugin/cities.csv (or None)
Out: data/admin/Subnet book/map.html     — the map page, the contacts inside it
     data/admin/Subnet book/book.geojson  — the same contacts in the open standard for map data
     data/admin/Subnet book/leaflet/      — the map library, so the page needs no other website

Why: the folders are good for Soulseek search, but a map shows where the network reaches.
The map is made from the same approved lists as the folders, so the two always agree, and
members download it from the admin like the rest of the book: no website, no server, no login.
GeoJSON: QGIS, uMap, Google My Maps or a later website can read the book without our code.
The Leaflet library (plugin/leaflet/, BSD licence) goes into the book, so the page works when the library's
website is gone. Only the map pictures come from OpenStreetMap; the contacts never leave the files.
Only the standard library: the Nicotine+ plugin cannot load other libraries.
"""

import json
import os
import shutil

PAGE_FILE = "map.html"
GEOJSON_FILE = "book.geojson"
LEAFLET_FOLDER = "plugin/leaflet"

# The page. DATA is replaced by the contacts as JSON (a browser cannot read book.geojson from
# a page opened from disk, so the page carries its own copy).
PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Subnet book — map</title>
<link rel="stylesheet" href="leaflet/leaflet.css">
<script src="leaflet/leaflet.js"></script>
<style>
  body { margin: 0; font-family: sans-serif; display: flex; height: 100vh; }
  #map { flex: 1; }
  #side { width: 340px; overflow-y: auto; padding: 12px; border-left: 1px solid #ccc; }
  .contact { border-bottom: 1px solid #eee; padding: 6px 0; font-size: 14px; }
  .small { color: #666; font-size: 12px; }
</style>
</head>
<body>
<div id="map"></div>
<div id="side">
  <b>Subnet book</b>
  <p class="small" id="total"></p>
  <label>Category <select id="category"><option value="">all</option></select></label>
  <h3 id="place">Click a dot to see its contacts.</h3>
  <div id="list"></div>
</div>
<script>
const DATA = __DATA__;

const map = L.map("map").setView([48, 8], 4);
L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", {
  maxZoom: 18, attribution: "&copy; OpenStreetMap contributors"
}).addTo(map);
const dots = L.layerGroup().addTo(map);

// The category list, from the contacts themselves.
const categories = [...new Set(DATA.places.flatMap(p => p.contacts.map(c => c.category)))].sort();
for (const name of categories) {
  const option = document.createElement("option");
  option.value = name;
  option.textContent = name;
  document.getElementById("category").appendChild(option);
}

// textContent, never innerHTML: a name in a list can then never run as code on the page.
function line(text, className) {
  const div = document.createElement("div");
  div.textContent = text;
  if (className) div.className = className;
  return div;
}

function show(place, contacts) {
  document.getElementById("place").textContent = place.city + ", " + place.country + " (" + contacts.length + ")";
  const list = document.getElementById("list");
  list.replaceChildren();
  for (const c of contacts) {
    const box = document.createElement("div");
    box.className = "contact";
    box.appendChild(line([c.name, c.job_title, c.company].filter(Boolean).join(" · ")));
    box.appendChild(line(c.email));
    box.appendChild(line(c.category + " · shared by " + c.added_by + " on " + c.date_added, "small"));
    list.appendChild(box);
  }
}

function draw() {
  const wanted = document.getElementById("category").value;
  dots.clearLayers();
  for (const place of DATA.places) {
    const contacts = place.contacts.filter(c => wanted === "" || c.category === wanted);
    if (contacts.length === 0) continue;
    const dot = L.circleMarker([place.lat, place.lon], {radius: 5 + Math.sqrt(contacts.length) * 2});
    dot.bindTooltip(place.city + " (" + contacts.length + ")");
    dot.on("click", () => show(place, contacts));
    dot.addTo(dots);
  }
}

document.getElementById("total").textContent = DATA.on_map + " contacts on the map. " +
  DATA.not_on_map + " have no known city: find them in the folders.";
document.getElementById("category").addEventListener("change", draw);
draw();
// Start with every dot in view (New York as well as Lisbon), not a fixed part of the world.
if (dots.getLayers().length > 0) map.fitBounds(L.featureGroup(dots.getLayers()).getBounds(), {padding: [30, 30]});
</script>
</body>
</html>
"""


def group_by_place(entries):
    # One entry per city with coordinates, with all its contacts. The rest is only counted.
    places = {}
    not_on_map = 0
    for contact, place in entries:
        if place is None or place.get("lat", "") == "":
            not_on_map = not_on_map + 1
            continue
        key = place["city"] + "|" + place["country"]
        if key not in places:
            places[key] = {"city": place["city"], "country": place["country"],
                           "lat": float(place["lat"]), "lon": float(place["lon"]), "contacts": []}
        places[key]["contacts"].append({"name": contact["name"], "job_title": contact["job_title"],
                                        "company": contact["company"], "email": contact["email"],
                                        "category": contact["category"], "added_by": contact["added_by"],
                                        "date_added": contact["date_added"]})
    return list(places.values()), not_on_map


def write_geojson(entries, path):
    # One "Feature" per contact: a point (longitude first, as GeoJSON wants) and the contact's fields.
    features = []
    for contact, place in entries:
        if place is None or place.get("lat", "") == "":
            continue
        point = {"type": "Point", "coordinates": [float(place["lon"]), float(place["lat"])]}
        fields = {"name": contact["name"], "job_title": contact["job_title"], "company": contact["company"],
                  "email": contact["email"], "category": contact["category"], "city": place["city"],
                  "country": place["country"], "added_by": contact["added_by"], "date_added": contact["date_added"]}
        features.append({"type": "Feature", "geometry": point, "properties": fields})
    with open(path, "w", encoding="utf-8") as file:
        json.dump({"type": "FeatureCollection", "features": features}, file, ensure_ascii=False, indent=1)


def write_map(entries, book_folder):
    places, not_on_map = group_by_place(entries)
    on_map = len(entries) - not_on_map
    data = json.dumps({"places": places, "on_map": on_map, "not_on_map": not_on_map}, ensure_ascii=False)
    # "</" inside the data could end the <script> block early; "<\/" means the same in JavaScript.
    data = data.replace("</", "<\\/")
    os.makedirs(book_folder, exist_ok=True)
    with open(os.path.join(book_folder, PAGE_FILE), "w", encoding="utf-8") as file:
        file.write(PAGE.replace("__DATA__", data))
    write_geojson(entries, os.path.join(book_folder, GEOJSON_FILE))
    shutil.copytree(LEAFLET_FOLDER, os.path.join(book_folder, "leaflet"), dirs_exist_ok=True)
    print(f"Wrote the map: {on_map} contacts on it, {not_on_map} without a known city")
