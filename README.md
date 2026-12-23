# Flash Sale Scheduler — Online Fashion Store

A runnable full-stack demonstration of half-open campaign intervals `[start, end)` using:
1. **Interval search tree** (randomized treap augmented with subtree `max_end`) for overlap detection.
2. **Segment tree** (range-add / point-query) for live banners at a requested minute.
3. **Union-of-intervals index** for merged sale periods and full-price gaps.

## Run locally

Python 3.10+ recommended.

```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate
pip install -r requirements.txt
uvicorn backend.main:app --reload
```

Open http://127.0.0.1:8000. API docs: http://127.0.0.1:8000/docs.
The SQLite database is created automatically at `backend/campaigns.db`.

## Sample inputs and outputs

Use local ISO date/time strings. The app treats times as local, timezone-naive values.

### 1. Add and detect overlaps

```http
POST /api/campaigns
Content-Type: application/json

{"name":"Denim Week","start":"2027-01-10T10:00","end":"2027-01-10T14:00","banner":"UP TO 50% OFF DENIM"}
```
Response when Sneaker Drop already exists from 12:00 to 16:00:

```json
{
  "campaign":{"id":1,"name":"Denim Week","start":"2027-01-10T10:00:00","end":"2027-01-10T14:00:00","banner":"UP TO 50% OFF DENIM"},
  "conflicts":[{"id":2,"name":"Sneaker Drop","start":"2027-01-10T12:00:00","end":"2027-01-10T16:00:00","banner":"SNEAKER DROP"}],
  "message":"Campaign created. Conflicts are informational; overlapping campaigns are allowed."
}
```
Overlap condition is `existing.start < new.end && new.start < existing.end`.
Touching boundaries do not overlap: `[10:00,12:00)` and `[12:00,14:00)`.

### 2. Segment-tree point query

```http
GET /api/live?at=2027-01-10T13:00
```
Returns every campaign live at 13:00, e.g. Denim Week and Sneaker Drop.
At exactly 14:00, Denim Week is no longer live.

### 3. Union periods and full-price gaps

With:
- Denim Week `[10:00,14:00)`
- Sneaker Drop `[12:00,16:00)`
- Summer Sale `[17:00,20:00)`
- Accessories `[19:00,22:00)`

`GET /api/calendar` returns union periods:
- `[10:00,16:00)`
- `[17:00,22:00)`

The gap between these sale periods is `[16:00,17:00)`. The API reports gaps for the entire calendar month.

### 4. Cancel a campaign

```http
DELETE /api/campaigns/2
```
Removes the campaign; all indexes are rebuilt from the remaining active campaigns on the next query.

## Data structures and complexity

Let `n` be the number of active campaigns, `M` the number of minute slots in the month, and `k` the number of overlapping results / reported union components.

| Operation | Structure | Complexity |
|---|---|---:|
| Treap insert | Interval tree | Expected `O(log n)` |
| Treap delete | Interval tree | Expected `O(log n)` |
| Report overlaps | Interval tree | Output-sensitive; expected `O(log n + k)` under balanced/pruned traversal |
| Segment range insertion | Segment tree | `O(log M)` canonical nodes |
| Segment point query | Segment tree | `O(log M + k)` |
| Segment rebuild | Segment tree | `O(n log M)` |
| Merge all intervals | Union index construction | `O(n log n)` |
| Report merged periods | Union index | `O(k)` |
| Report full-price gaps | Union index | `O(k)` |
| Cancel campaign + refresh indexes | Current simple service | `O(n log n + n log M)` overall |

## Important academic note: Brass Section 4.3

The `UnionTree` in this starter application is a **balanced, sorted union-interval index rebuilt after mutations**. It correctly reports the union and gaps, but it is **not a literal implementation of Brass's Section 4.3 transfer-pointer union tree**. Do not claim the latter in a viva/report unless you replace this module with the exact structure from the prescribed text. The current rebuild-based implementation deliberately documents its actual `O(n log n)` update/rebuild cost rather than claiming logarithmic dynamic updates.

## Tests

```bash
pytest -q
```

## GitHub

Create an empty repository on GitHub, then run:

```bash
git init
git add .
git commit -m "Build flash sale scheduler"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/flash-sale-scheduler.git
git push -u origin main
```

Do not commit `backend/campaigns.db`, virtual environments, or secrets.
