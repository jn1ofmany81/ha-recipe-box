# Recipe Box for Home Assistant
Store recipes locally and read them on any dashboard.

## Install
Settings > Marketplace > add this repository by link, install, then add **Recipe Box** under Devices & services.

## Import from Google Keep
1. Export Keep with Google Takeout.
2. Put the zip (or single .json notes) in `/config/recipe_box_import/`.
3. Run the action `recipe_box.import_keep`.

## Card
```yaml
type: custom:recipe-box-card
```
