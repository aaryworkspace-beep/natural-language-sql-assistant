"""Validate and copy raw Olist CSVs to processed CSVs, recording transformations."""
import json
import pandas as pd
from dataset_config import RAW, PROCESSED, FILES, KEYS, FOREIGN

def main():
    frames = {}
    summary = {}
    for table, filename in FILES.items():
        frame = pd.read_csv(RAW / filename, dtype=str, keep_default_na=False, encoding='utf-8-sig')
        before = len(frame)
        missing = {c: int((frame[c] == '').sum()) for c in frame if (frame[c] == '').any()}
        zip_padded = {}
        for c in frame:
            if 'zip_code_prefix' in c:
                if not frame[c].str.fullmatch(r'\d{1,5}').all():
                    raise ValueError(f'{table}.{c}: invalid ZIP prefix')
                zip_padded[c] = int((frame[c].str.len() < 5).sum())
                frame[c] = frame[c].str.zfill(5)
            if c in {'price','freight_value','payment_value','geolocation_lat','geolocation_lng','order_item_id','payment_sequential','payment_installments','review_score','product_name_lenght','product_description_lenght','product_photos_qty','product_weight_g','product_length_cm','product_height_cm','product_width_cm'}:
                values = frame[c].replace('', pd.NA)
                parsed = pd.to_numeric(values, errors='coerce')
                if (values.notna() & parsed.isna()).any():
                    raise ValueError(f'{table}.{c}: invalid numeric value')
                if c not in {'geolocation_lat','geolocation_lng'} and (parsed.dropna() < 0).any():
                    raise ValueError(f'{table}.{c}: negative value')
                if c not in {'price','freight_value','payment_value','geolocation_lat','geolocation_lng'} and ((parsed.dropna() % 1) != 0).any():
                    raise ValueError(f'{table}.{c}: non-integer value')
            if c.endswith('_date') or c.endswith('_timestamp') or c == 'order_approved_at':
                values = frame[c].replace('', pd.NA)
                if (values.notna() & pd.to_datetime(values, format='%Y-%m-%d %H:%M:%S', errors='coerce').isna()).any():
                    raise ValueError(f'{table}.{c}: invalid timestamp')
        duplicates = int(frame.duplicated().sum())
        if table == 'geolocation':
            frame = frame.drop_duplicates()
        if table in KEYS and (frame[KEYS[table]].eq('').any().any() or frame.duplicated(KEYS[table]).any()):
            raise ValueError(f'{table}: missing or duplicate primary key')
        frames[table] = frame
        summary[table] = {'input_rows': before, 'output_rows': len(frame), 'exact_duplicates_found': duplicates, 'duplicates_removed': duplicates if table == 'geolocation' else 0, 'empty_values_to_sql_null': missing, 'zip_prefixes_padded': zip_padded}
        print(f'{table}: {before:,} -> {len(frame):,} rows', flush=True)
    fk_checks = {}
    for source, column, target, target_column in FOREIGN:
        count = int((~frames[source][column].isin(frames[target][target_column])).sum())
        fk_checks[f'{source}.{column} -> {target}.{target_column}'] = count
        if count:
            raise ValueError(f'Unmatched foreign keys: {source}.{column}: {count}')
    unmatched = frames['products'].loc[lambda x: x.product_category_name.ne('') & ~x.product_category_name.isin(frames['product_category_translation'].product_category_name), 'product_category_name'].value_counts().to_dict()
    PROCESSED.mkdir(parents=True, exist_ok=True)
    for table, filename in FILES.items():
        frames[table].to_csv(PROCESSED / filename, index=False)
    (PROCESSED / 'cleaning_summary.json').write_text(json.dumps({'tables': summary, 'unmatched_foreign_key_rows': fk_checks, 'untranslated_product_categories': unmatched, 'notes': ['Empty CSV fields remain empty and are imported as SQL NULL.', 'ZIP prefixes padded to five characters.', 'Only exact geolocation duplicates removed.']}, indent=2) + '\n')

if __name__ == '__main__':
    main()
