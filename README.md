# ohtuvarasto26

Tänne palautetaan Ohjelmistotuotannon (TKT20006, "Ohtu") ensimmäiset tehtävät.

[![Workflow action status badge](https://github.com/puuhapake/ohtuvarasto26/actions/workflows/main.yml/badge.svg)](https://github.com/puuhapake/ohtuvarasto26/actions)
[![codecov](https://codecov.io/github/puuhapake/ohtuvarasto26/graph/badge.svg?token=ZBW0LHJFHA)](https://codecov.io/github/puuhapake/ohtuvarasto26)

## Warehouse web app

Run the local Flask app with:

```sh
uv run flask --app src.webapp run
```

Open <http://127.0.0.1:5000/> to create warehouses and manage their stock.
Warehouse data is held in memory and resets when the app restarts.

