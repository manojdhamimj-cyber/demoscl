# Production Samples (Results & Routines)

This document provides sample formats for Exam Results and Exam Routines as requested for production preparation.

## 1. Exam Routine Sample (CSV/Excel Format)

When uploading an exam routine in the admin panel, use the following structure:

| Date | Time | Subject | Grade | Room |
|------|------|---------|-------|------|
| 2026-04-15 | 10:00 AM - 01:00 PM | Mathematics | Grade 10 | Block A - Room 101 |
| 2026-04-16 | 10:00 AM - 01:00 PM | English | Grade 10 | Block A - Room 101 |
| 2026-04-17 | 10:00 AM - 01:00 PM | Science | Grade 10 | Block A - Room 101 |

## 2. Student Result Sample (CSV/Excel Format)

When uploading student results in the admin panel, you can now use **Excel (.xlsx) or CSV files**. You can include students from multiple classes in a single batch by adding a `class` column. You can also add a `section` column. Roll numbers can be as simple as `1`, `2`, `3`.

| class | section | roll_number | name | dob | math_th | math_pr | math_final | science_th | science_pr | science_final | gpa | grade | division |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| IV | A | 1 | Aayush Sharma | 2012-05-15 | 60 | 25 | A | 58 | 24 | A | 3.6 | A | Distinction |
| five | B | 2 | Sita Thapa | 2010-06-20 | 40 | 22 | B | 50 | 22 | B+ | 3.2 | B+ | First Division |
| 8 | | 3 | Rahul KC | 2008-01-10 | 65 | 24 | A+ | 60 | 25 | A | 3.8 | A+ | Distinction |

## 2. Student Result Sample (JSON/API Format)

For the `StudentResult` model, the data typically looks like this in the database:

```json
{
  "batch": "First Terminal Examination 2082",
  "student_name": "Aayush Sharma",
  "roll_number": "AVN-2082-001",
  "dob": "2010-05-15",
  "grades": {
    "Mathematics": {"grade": "A+", "point": 4.0},
    "Science": {"grade": "A", "point": 3.6},
    "English": {"grade": "B+", "point": 3.2},
    "Nepali": {"grade": "A", "point": 3.6},
    "Social Studies": {"grade": "A+", "point": 4.0}
  },
  "total_gpa": 3.68,
  "remarks": "Excellent performance in logical subjects."
}
```

## 3. Production Environment Checklist

Before going live on Compute Engine, ensure:

1. **Environment Variables**: `ENVIRONMENT=production` must be set in your `.env` file.
2. **Collect Static**: Run `python manage.py collectstatic` to gather all CSS/JS.
3. **Migrate**: Run `python manage.py migrate` to create PostgreSQL tables.
4. **Superuser**: Run `python manage.py createsuperuser` to access the admin panel.
5. **Security Check**: Run `python manage.py check --deploy` and address any warnings.
6. **SSL**: Ensure Nginx is configured with Certbot for HTTPS.
7. **Database Backup**: Schedule regular backups of the PostgreSQL database using `pg_dump`.

## 4. Quick Production Database Check

On the GCE terminal, you can verify your PostgreSQL connection:

```bash
# Connect to your production DB
psql -h localhost -U cms_user -d school_cms

# List tables to ensure migrations worked
\dt
```
