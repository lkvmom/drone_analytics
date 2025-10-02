# app/services/test_geo.py
import geopandas as gpd

def test_shapefile():
    gdf = gpd.read_file("data/regions/ru.json")
    print("✅ Шейп-файл загружен")
    print(f"Количество регионов: {len(gdf)}")
    print("Первые 5 регионов:")
    print(gdf[["name", "iso3166"]].head() if "name" in gdf.columns else gdf.head())

if __name__ == "__main__":
    test_shapefile()