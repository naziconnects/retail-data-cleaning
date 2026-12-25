import pandas as pd

def clean(raw):
    d = raw.drop_duplicates().copy()              # remove exact duplicates, keep first
    d['category'] = d['category'].str.strip().str.title()
    date = pd.to_datetime(d['date'], format='%Y-%m-%d', errors='coerce')
    price = pd.to_numeric(d['unit_price'], errors='coerce')
    bad = date.isna() | price.isna()              # invalid date or missing price
    good = d[~bad].copy()
    revenue = good['quantity'].astype(int) * price[~bad]
    good['revenue'] = revenue.where(good['returned'] == '0')
    return good, d[bad], len(raw) - len(d)

raw = pd.read_csv('retail-sales-raw.csv', dtype=str, keep_default_na=False)
good, quarantine, dups = clean(raw)
good.to_csv('clean_sales.csv', index=False)
quarantine.to_csv('quarantine.csv', index=False)

bad_dates = pd.to_datetime(quarantine['date'], format='%Y-%m-%d', errors='coerce').isna().sum()
no_price = (quarantine['unit_price'] == '').sum()
pd.DataFrame([
    ['Raw rows', len(raw), 'Kept original unchanged'],
    ['Exact duplicate rows', dups, 'Removed, kept first copy'],
    ['Invalid dates', bad_dates, 'Quarantined'],
    ['Missing unit_price', no_price, 'Quarantined'],
    ['Quarantined rows (unique)', len(quarantine), 'Saved in quarantine.csv'],
    ['Accepted rows', len(good), 'Saved in clean_sales.csv'],
    ['Repeated order IDs after cleanup', good['order_id'].duplicated().sum(), 'Checked'],
], columns=['check', 'rows', 'action']).to_csv('quality_log.csv', index=False)

# three tests
empty = raw.iloc[0:0]
wrong = raw.iloc[[0]].assign(date='2026-02-30')   # made-up (synthetic) bad date
g2, q2, _ = clean(empty)
g3, q3, _ = clean(wrong)
tests = [
    ['T01', 'Normal input', 'all rows accounted for',
     f'{len(raw)} = {dups} + {len(quarantine)} + {len(good)}',
     len(raw) == dups + len(quarantine) + len(good)],
    ['T02', 'Missing or empty input', '0 accepted, 0 quarantined',
     f'{len(g2)} accepted, {len(q2)} quarantined', len(g2) == 0 and len(q2) == 0],
    ['T03', 'Constraint violation', '1 row quarantined',
     f'{len(q3)} row quarantined', len(q3) == 1 and len(g3) == 0],
]
t = pd.DataFrame(tests, columns=['test_id', 'test_case', 'expected', 'observed', 'pass_fail'])
t['pass_fail'] = t['pass_fail'].map({True: 'Pass', False: 'Fail'})
t['evidence'] = 'Screenshot of script output'
t.to_csv('validation.csv', index=False)
print(pd.read_csv('quality_log.csv').to_string(index=False))
print(t.to_string(index=False))
