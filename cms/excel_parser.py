import io
import csv
import re
from datetime import datetime
import openpyxl


def parse_student_ledger(file_bytes, filename=""):
    """
    Position-agnostic Excel & CSV student ledger parser.
    Dynamically scans header & sub-header rows to extract student results,
    subject grades, GPA, Total Marks, and Class Rank regardless of column shifts.
    """
    filename_lower = filename.lower()
    parse_warnings = []
    
    if filename_lower.endswith('.csv'):
        rows = _read_csv_rows(file_bytes)
    else:
        rows = _read_excel_rows(file_bytes)
        
    if not rows:
        return {
            'error': "File is empty or could not be read.",
            'metadata': {},
            'students': [],
            'subjects_found': [],
            'parse_warnings': ["File contains no readable rows."]
        }
        
    # 1. Detect Metadata (Title, Class Level, Academic Year) from top 15 rows
    metadata = _extract_metadata(rows)
    
    # 2. Find Header & Sub-header Rows
    header_idx = _find_header_row_index(rows)
    if header_idx == -1:
        return {
            'error': "Could not find header row containing 'SN'/'Roll' and 'Name'.",
            'metadata': metadata,
            'students': [],
            'subjects_found': [],
            'parse_warnings': ["Missing required header columns ('SN' or 'Roll Number' and 'Name of Student')."]
        }
        
    main_header = rows[header_idx]
    sub_header = rows[header_idx + 1] if (header_idx + 1 < len(rows)) else None
    
    # Check if sub_header actually contains grade keywords (TH, PR, GP, TOT, G, G.P.)
    has_sub_header = False
    if sub_header:
        sub_str = ' '.join([str(c or '').strip().upper() for c in sub_header])
        if any(kw in sub_str for kw in ['TH', 'PR', 'GP', 'G.P.', 'TOT', 'THEORY', 'PRACTICAL', 'GRADE', 'G']):
            has_sub_header = True
            
    # 3. Map Columns & Subjects
    mapping = _build_column_mapping(main_header, sub_header if has_sub_header else None)
    
    # 4. Extract Student Rows
    data_start_idx = header_idx + (2 if has_sub_header else 1)
    students, extraction_warnings = _extract_students(rows, data_start_idx, mapping)
    parse_warnings.extend(extraction_warnings)
    
    return {
        'error': None,
        'metadata': metadata,
        'students': students,
        'subjects_found': mapping['subjects_list'],
        'parse_warnings': parse_warnings
    }


def _read_excel_rows(file_bytes):
    try:
        wb = openpyxl.load_workbook(filename=io.BytesIO(file_bytes), data_only=True)
        sheet = None
        for name in wb.sheetnames:
            s = wb[name]
            if s.max_row > 3 and s.max_column > 5:
                sheet = s
                break
        if not sheet:
            sheet = wb.active
        return list(sheet.iter_rows(values_only=True))
    except Exception as e:
        return []


def _read_csv_rows(file_bytes):
    try:
        try:
            content = file_bytes.decode('utf-8-sig')
        except UnicodeDecodeError:
            content = file_bytes.decode('latin-1')
        lines = content.splitlines()
        reader = csv.reader(lines)
        return [list(row) for row in reader if any(row)]
    except Exception as e:
        return []


def _extract_metadata(rows):
    title = ""
    level = "secondary"
    class_name = ""
    year = ""
    
    # Scan first 15 rows for text
    for r_idx in range(min(15, len(rows))):
        row = rows[r_idx]
        if not row: continue
        row_str = ' '.join([str(c).strip() for c in row if c is not None])
        if not row_str: continue
        
        row_lower = row_str.lower()
        if any(term in row_lower for term in ['exam', 'annual', 'terminal', 'test', 'result', 'ledger']):
            if not title:
                title = row_str.strip()
                
        # Extract class / level e.g. Class-VII, Class 7, Grade 10
        if not class_name and ('class' in row_lower or 'grade' in row_lower):
            m = re.search(r'(class|grade)[-\s:]*([ivxlc0-9]+)', row_str, re.IGNORECASE)
            if m:
                class_name = f"Class {m.group(2).upper()}"
                raw_c = m.group(2).lower()
                if raw_c in ['1', '2', '3', '4', '5', 'i', 'ii', 'iii', 'iv', 'v']:
                    level = 'primary'
                elif raw_c in ['6', '7', '8', 'vi', 'vii', 'viii']:
                    level = 'lower_secondary'
                elif raw_c in ['9', '10', 'ix', 'x']:
                    level = 'secondary'
                elif raw_c in ['11', '12', 'xi', 'xii']:
                    level = 'plus_2'
                    
        # Extract Year (4 digit e.g. 2080, 2081, 2082, 2024)
        if not year:
            y_match = re.search(r'\b(20[0-9]{2})\b', row_str)
            if y_match:
                year = y_match.group(1)
                
    if not title:
        title = f"{class_name} Result" if class_name else "Student Examination Results"
    if not year:
        year = str(datetime.now().year)
        
    return {
        'title': title,
        'level': level,
        'class_name': class_name,
        'academic_year': year
    }


def _find_header_row_index(rows):
    for idx in range(min(20, len(rows))):
        row = rows[idx]
        if not row: continue
        row_str_list = [str(c or '').strip().lower() for c in row]
        has_sn = any(v in ['sn', 's.n.', 's.n', 'roll', 'roll no', 'roll_no', 'roll_number', 'symbol no'] for v in row_str_list)
        has_name = any('name' in v for v in row_str_list)
        if has_sn and has_name:
            return idx
    return -1


def _build_column_mapping(main_header, sub_header=None):
    sn_col = -1
    name_col = -1
    dob_col = -1
    gpa_col = -1
    total_col = -1
    percentage_col = -1
    rank_col = -1
    remarks_col = -1
    
    subject_map = {} # {subj_name: {'th': col, 'pr': col, 'final': col, 'gp': col, 'grade': col}}
    subjects_list = []
    
    curr_subj = None
    
    for c_idx in range(len(main_header)):
        val_main = str(main_header[c_idx] or '').strip()
        val_sub = str(sub_header[c_idx] or '').strip() if sub_header and c_idx < len(sub_header) else ''
        
        main_u = val_main.upper()
        sub_u = val_sub.upper()
        
        if main_u in ['SN', 'S.N.', 'S.N', 'ROLL', 'ROLL NO', 'ROLL_NO', 'ROLL_NUMBER', 'SYMBOL NO']:
            sn_col = c_idx
            continue
        if 'NAME' in main_u and name_col == -1:
            name_col = c_idx
            continue
        if main_u in ['DOB', 'DATE OF BIRTH']:
            dob_col = c_idx
            continue
        if main_u == 'GPA' or sub_u == 'GPA':
            gpa_col = c_idx
            continue
        if main_u in ['TOTAL', 'TOT', 'TOTAL MARKS', 'TOTAL_MARKS'] or sub_u in ['TOTAL MARKS']:
            total_col = c_idx
            continue
        if main_u in ['%', 'PERCENTAGE', 'PERCENT'] or sub_u in ['%']:
            percentage_col = c_idx
            continue
        if main_u in ['RANK', 'POS', 'POSITION', 'CLASS RANK'] or sub_u in ['RANK']:
            rank_col = c_idx
            continue
        if main_u in ['REMARKS', 'RESULT', 'DIVISION']:
            remarks_col = c_idx
            continue
            
        # Detect subject name
        if val_main and main_u not in ['SN', 'NAME', 'GPA', 'TOTAL', '%', 'RANK', 'REMARKS', 'RESULT', 'DIVISION']:
            curr_subj = val_main
            if curr_subj not in subject_map:
                subject_map[curr_subj] = {'th': -1, 'pr': -1, 'final': -1, 'gp': -1, 'grade': -1}
                subjects_list.append(curr_subj)
                
        if curr_subj:
            target = subject_map[curr_subj]
            if sub_u in ['T', 'TH', 'THEORY']:
                target['th'] = c_idx
            elif sub_u in ['P', 'PR', 'PRACTICAL', 'A', 'IN', 'INT']:
                target['pr'] = c_idx
            elif sub_u in ['TOT', 'TOTAL', 'MARKS', 'FINAL']:
                target['final'] = c_idx
            elif sub_u in ['G.P.', 'GP', 'GRADE POINT']:
                target['gp'] = c_idx
            elif sub_u in ['G', 'GR', 'GRADE']:
                if target['grade'] == -1:
                    target['grade'] = c_idx
                elif target['final'] == -1:
                    target['final'] = c_idx

    return {
        'main_header': main_header,
        'sub_header': sub_header,
        'sn_col': sn_col,
        'name_col': name_col,
        'dob_col': dob_col,
        'gpa_col': gpa_col,
        'total_col': total_col,
        'percentage_col': percentage_col,
        'rank_col': rank_col,
        'remarks_col': remarks_col,
        'subject_map': subject_map,
        'subjects_list': subjects_list
    }


def _extract_students(rows, start_idx, mapping):
    students = []
    warnings = []
    
    sn_col = mapping['sn_col']
    name_col = mapping['name_col']
    dob_col = mapping['dob_col']
    gpa_col = mapping['gpa_col']
    total_col = mapping['total_col']
    pct_col = mapping['percentage_col']
    rank_col = mapping['rank_col']
    remarks_col = mapping['remarks_col']
    subject_map = mapping['subject_map']
    
    for r_idx in range(start_idx, len(rows)):
        row = rows[r_idx]
        if not row or not any(row):
            continue
            
        name_val = str(row[name_col] or '').strip() if name_col != -1 and name_col < len(row) else ''
        sn_val = str(row[sn_col] or '').strip() if sn_col != -1 and sn_col < len(row) else ''
        
        if sn_val and sn_val.endswith('.0'):
            sn_val = sn_val[:-2]
            
        if not name_val or name_val.lower() in ['none', 'null', 'total', 'average', 'gpa']:
            continue
            
        dob_val = None
        if dob_col != -1 and dob_col < len(row) and row[dob_col]:
            raw_d = row[dob_col]
            if isinstance(raw_d, datetime):
                dob_val = raw_d.strftime('%Y-%m-%d')
            else:
                str_d = str(raw_d).strip()
                if str_d and str_d != 'x' and str_d != '-':
                    dob_val = str_d
                    
        gpa_val = _clean_number(row[gpa_col] if gpa_col != -1 and gpa_col < len(row) else None)
        tot_val = _clean_number(row[total_col] if total_col != -1 and total_col < len(row) else None)
        pct_val = _clean_number(row[pct_col] if pct_col != -1 and pct_col < len(row) else None)
        rank_val = _clean_int(row[rank_col] if rank_col != -1 and rank_col < len(row) else None)
        remarks_val = str(row[remarks_col] or '').strip() if remarks_col != -1 and remarks_col < len(row) else ''
        
        subjects_data = []
        has_ng = False
        raw_columns = {}

        # Capture ALL column values losslessly
        main_header = mapping.get('main_header', [])
        sub_header = mapping.get('sub_header', [])
        for c_idx, cell_val in enumerate(row):
            if cell_val is not None and str(cell_val).strip():
                h_main = str(main_header[c_idx] or '').strip() if c_idx < len(main_header) else ''
                h_sub = str(sub_header[c_idx] or '').strip() if sub_header and c_idx < len(sub_header) else ''
                col_key = f"{h_main}_{h_sub}".strip('_') if (h_main and h_sub) else (h_main or h_sub or f"col_{c_idx+1}")
                raw_columns[col_key] = str(cell_val).strip()

        for subj_name in mapping['subjects_list']:
            cols = subject_map[subj_name]
            th = _get_cell_str(row, cols['th'])
            pr = _get_cell_str(row, cols['pr'])
            final = _get_cell_str(row, cols['final']) or _get_cell_str(row, cols['grade'])
            gp = _clean_number(_get_cell_str(row, cols['gp']))
            
            if final in ['NG', 'F', 'FAIL', 'Abs', 'ABSENT']:
                has_ng = True
                
            subjects_data.append({
                'name': subj_name,
                'th': th,
                'pr': pr,
                'final': final,
                'gp': str(gp) if gp is not None else ''
            })
            
        grade = "PASSED"
        division = remarks_val or "Passed"
        
        if has_ng:
            grade = "NG"
            division = "Not Graded"
        elif gpa_val is not None:
            try:
                g = float(gpa_val)
                if g >= 3.6: grade = "A+"
                elif g >= 3.2: grade = "A"
                elif g >= 2.8: grade = "B+"
                elif g >= 2.4: grade = "B"
                elif g >= 2.0: grade = "C+"
                elif g >= 1.6: grade = "C"
                elif g > 0: grade = "D"
                else:
                    grade = "NG"
                    division = "Not Graded"
            except ValueError:
                pass
                
        students.append({
            'row_num': r_idx + 1,
            'roll_number': sn_val or str(len(students) + 1),
            'name': name_val,
            'dob': dob_val,
            'gpa': gpa_val,
            'total_marks': tot_val,
            'percentage': pct_val,
            'rank': rank_val,
            'grade': grade,
            'division': division,
            'subjects': subjects_data,
            'raw_columns': raw_columns
        })
        
    return students, warnings


def _clean_number(val):
    if val is None: return None
    s = str(val).strip()
    if not s or s.lower() in ['none', 'null', 'x', '-']: return None
    try:
        f = float(s)
        return round(f, 2)
    except ValueError:
        return s


def _clean_int(val):
    if val is None: return None
    s = str(val).strip()
    if not s or s.lower() in ['none', 'null', 'x', '-']: return None
    try:
        if s.endswith('.0'): s = s[:-2]
        return int(s)
    except ValueError:
        return s


def _get_cell_str(row, col_idx):
    if col_idx == -1 or col_idx >= len(row):
        return ''
    val = row[col_idx]
    if val is None: return ''
    s = str(val).strip()
    if s.endswith('.0') and s[:-2].isdigit():
        return s[:-2]
    return s
