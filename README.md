# Campus Lost & Found

University mein gum hui cheezon ko report karne, match karne aur asli malik tak pohanchane ka portal.

## Team
| Name | Role |
|---|---|
| Zahid Iqbal | Product Owner + Scrum Master |
| Shumail | Developer |
| Talha | Developer |
| Sufyan | Developer |
| Junaid | Developer |
| Ma'am | Supervisor (read only) |

## Documents
- [Product Backlog](docs/PRODUCT_BACKLOG.md)
- [Contributing: Git rules](CONTRIBUTING.md)

## Branches
- `main`: sirf final, chalne wala code
- `develop`: team ka mila hua kaam (default branch)
- `feature/<issue-number>-<short-name>`: har task ki apni branch

## Run the app
Needs Python 3.10 or newer.

```bash
git clone https://github.com/uoh-lost-found/campus-lost-found.git
cd campus-lost-found
python -m venv venv
venv\Scripts\activate          # Linux/Mac: source venv/bin/activate
pip install -r requirements.txt
python app.py                  # http://127.0.0.1:5000
python -m pytest               # run the tests
```

The data is kept in memory, so it is cleared when the app stops. Admin routes need the header `X-Admin-Key` (default `dev-admin`, change it with the `ADMIN_KEY` environment variable).

| Route | What it does |
|---|---|
| `POST /lost` | student reports a lost item (status Pending) |
| `POST /found` | finder reports a found item, photo required |
| `GET /items?q=&category=` | search published items |
| `GET /admin/pending` | admin sees pending posts |
| `POST /admin/<id>/approve` or `/reject` | admin review |
| `GET /admin/<id>/matches` | suggested matches for a lost item |
| `POST /claims` | owner proves colour and brand, item becomes Verified |
| `POST /admin/<id>/handover` | only a Verified item can become Resolved |
