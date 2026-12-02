"""Validate Indian source data and write lossless processed CSVs and a manifest."""
import hashlib
import json
import re
import pandas as pd
from indian_config import RAW, PROCESSED, TABLES, KEYS, OPTIONAL

DATES = {'Date_of_Birth', 'Registration_Date', 'Order_Date', 'Delivery_Date'}
INTEGER = {'Age', 'Total_Orders', 'Stock_Quantity', 'Total_Reviews', 'Quantity', 'Customer_Age'}
DECIMALS = {'Total_Spent': (15, 2), 'Original_Price': (15, 2), 'Discount_Percent': (5, 2), 'Discount_Amount': (15, 2), 'Selling_Price': (15, 2), 'Weight_kg': (10, 3), 'Avg_Rating': (4, 2), 'Unit_Price': (15, 2), 'Order_Value': (15, 2), 'Shipping_Cost': (15, 2), 'Coupon_Discount': (15, 2), 'Total_Amount': (15, 2), 'Rating': (3, 1)}
HEADERS = {
    'customers': 'Customer_ID,Customer_Name,Gender,Age,Age_Group,Date_of_Birth,Email,Phone,City,State,Pincode,Registration_Date,Customer_Tier,Total_Orders,Total_Spent'.split(','),
    'products': 'Product_ID,Product_Name,Category,Brand,Original_Price,Discount_Percent,Discount_Amount,Selling_Price,Stock_Quantity,Weight_kg,Avg_Rating,Total_Reviews'.split(','),
    'sales': 'Order_ID,Customer_ID,Product_ID,Order_Date,Order_Time,Delivery_Date,Quantity,Unit_Price,Order_Value,Shipping_Cost,Coupon_Code,Coupon_Discount,Total_Amount,Payment_Mode,Order_Status,Rating,Review_Text,City,State,Customer_Age,Customer_Age_Group'.split(','),
}

def sha(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()

def main():
    frames, summary = {}, {}
    for name in TABLES:
        path = RAW / f'{name}.csv'
        df = pd.read_csv(path, dtype=str, keep_default_na=False, encoding='utf-8-sig')
        if list(df.columns) != HEADERS[name]:
            raise ValueError(f'{name}: unexpected CSV headers')
        for col in df:
            s = df[col]
            missing = s.eq('')
            if missing.any() and col not in OPTIONAL.get(name, set()):
                raise ValueError(f'{name}.{col}: {missing.sum()} required values missing')
            values = s[~missing]
            if col in DATES:
                valid = values.str.fullmatch(r'\d{4}-\d{2}-\d{2}') & pd.to_datetime(values, format='%Y-%m-%d', errors='coerce').notna()
                if not valid.all(): raise ValueError(f'{name}.{col}: {(~valid).sum()} invalid dates')
            if col == 'Order_Time':
                valid = values.str.fullmatch(r'(?:[01]\d|2[0-3]):[0-5]\d:[0-5]\d')
                if not valid.all(): raise ValueError(f'{name}.{col}: {(~valid).sum()} invalid times')
            if col in INTEGER:
                valid = values.str.fullmatch(r'\d+')
                if not valid.all(): raise ValueError(f'{name}.{col}: {(~valid).sum()} invalid integers')
                limit = 65535 if col in {'Age', 'Customer_Age'} else 4294967295
                if (values.map(int) > limit).any(): raise ValueError(f'{name}.{col}: integer exceeds SQL type')
            if col in DECIMALS:
                precision, scale = DECIMALS[col]
                sign = '-?' if col == 'Total_Amount' else ''
                valid = values.str.fullmatch(sign + rf'\d{{1,{precision-scale}}}(?:\.\d{{1,{scale}}})?')
                if not valid.all(): raise ValueError(f'{name}.{col}: {(~valid).sum()} invalid or out-of-range decimals')
        if df[KEYS[name]].duplicated().any(): raise ValueError(f'{name}: duplicate primary key')
        frames[name] = df
        summary[name] = {'rows': len(df), 'raw_sha256': sha(path), 'missing': {c: int(df[c].eq('').sum()) for c in df if df[c].eq('').any()}, 'duplicate_rows': int(df.duplicated().sum())}
        print(f'{name}: validated {len(df):,} rows', flush=True)
    for column, parent in [('Customer_ID', 'customers'), ('Product_ID', 'products')]:
        unmatched = int((~frames['sales'][column].isin(frames[parent][column])).sum())
        if unmatched: raise ValueError(f'sales.{column}: {unmatched} unmatched values')
    summary['sales']['negative_total_amount_rows'] = int(frames['sales']['Total_Amount'].str.startswith('-').sum())
    PROCESSED.mkdir(parents=True, exist_ok=True)
    for name in TABLES:
        path = PROCESSED / f'{name}.csv'
        frames[name].to_csv(path, index=False)
        summary[name]['processed_sha256'] = sha(path)
    (PROCESSED / 'cleaning_manifest.json').write_text(json.dumps(summary, indent=2) + '\n', encoding='utf-8')
    print('Wrote processed CSVs and cleaning manifest.', flush=True)

if __name__ == '__main__': main()
