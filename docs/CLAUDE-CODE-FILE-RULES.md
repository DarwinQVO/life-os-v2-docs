# ⚠️ CRITICAL: FILE ORGANIZATION RULES FOR CLAUDE CODE

## 🚨 MANDATORY: NEVER CREATE FILES OUTSIDE THE DEFINED STRUCTURE

### ❌ ABSOLUTELY FORBIDDEN:
```bash
# NEVER DO THIS:
/test.py                    ❌ Random test files in root
/backend/test_quick.py      ❌ Random test files scattered
/app.py                     ❌ Duplicate entry points
/src/                       ❌ Creating new folder structures
/backend/src/               ❌ Nested src folders
/frontend/components.tsx    ❌ Files outside organized folders
/test1.py, /test2.py       ❌ Numbered test files
/old_main.py               ❌ "Old" versions of files
/main_backup.py            ❌ Backup files
```

### ✅ ALWAYS FOLLOW THIS STRUCTURE:
```bash
life-os-v2/
├── backend/
│   ├── app/               # ALL Python code goes here
│   │   ├── main.py       # ONE entry point only
│   │   ├── models/       # Database models ONLY here
│   │   ├── schemas/      # Pydantic schemas ONLY here
│   │   ├── api/          # Routes ONLY here
│   │   ├── pipeline/     # Pipeline phases ONLY here
│   │   └── services/     # Business logic ONLY here
│   └── tests/            # ALL backend tests here
│       ├── conftest.py   # Shared fixtures
│       └── test_*.py     # Test files with test_ prefix
│
├── frontend/
│   ├── src/              # ALL React code goes here
│   │   ├── App.tsx       # ONE main component
│   │   ├── components/   # Reusable components ONLY
│   │   ├── views/        # Page components ONLY
│   │   └── services/     # API calls ONLY
│   └── tests/            # ALL frontend tests here
│
├── fact-types/           # YAML configs ONLY
├── data/                 # Test data and uploads ONLY
└── scripts/              # Utility scripts ONLY
```

## 📁 STRICT RULES FOR FILE OPERATIONS

### 1. BEFORE Creating ANY New File:
```python
# ALWAYS ASK YOURSELF:
1. Does this file already exist? → UPDATE it, don't create new
2. Where does it belong? → Use EXACT structure above
3. Is this a test? → Goes in tests/ folder ONLY
4. Is this temporary? → DON'T CREATE IT
```

### 2. When UPDATING Files:
```python
# CORRECT approach:
1. CHECK if file exists first
2. UPDATE the existing file
3. NEVER create numbered versions (file1.py, file2.py)
4. NEVER create backup files (file_old.py, file_backup.py)

# Use str_replace, NOT create_file for updates:
str_replace(
    path="backend/app/models/nodes.py",
    old_str="existing code",
    new_str="updated code"
)
```

### 3. When Creating TESTS:
```python
# ALL tests go in designated test folders:
backend/tests/test_pipeline.py     ✅ Correct
backend/app/test.py                 ❌ Wrong!
test_integration.py                 ❌ Wrong!

# Test file naming:
test_pipeline.py                    ✅ Correct (starts with test_)
pipeline_test.py                     ❌ Wrong!
test.py                             ❌ Wrong!
```

### 4. When User Reports an Error:
```python
# DO NOT:
- Create a new "fixed" version of the file ❌
- Create a test file to debug ❌
- Create alternative implementations ❌

# DO:
1. UPDATE the existing file ✅
2. Run existing tests ✅
3. Fix in place ✅
```

## 🔄 CORRECTION WORKFLOW

### When User Says "Fix X":
```yaml
WRONG WAY:
  1. Create new file with fix
  2. Create test_fix.py
  3. Leave old broken file
  Result: Duplicate files, confusion

RIGHT WAY:
  1. Identify EXACT file with issue
  2. Use str_replace to fix IN PLACE
  3. Update existing tests if needed
  Result: Clean structure maintained
```

### Example Correction Flow:
```python
# User: "The clustering isn't working correctly"

# ❌ WRONG:
create_file("backend/app/pipeline/cluster_fixed.py")
create_file("test_clustering.py")
create_file("backend/cluster_new.py")

# ✅ CORRECT:
str_replace(
    path="backend/app/pipeline/cluster/identity_resolver.py",
    old_str="threshold = 0.5",
    new_str="threshold = 0.85"
)
```

## 🗂️ FILE NAMING CONVENTIONS

### ALWAYS Use:
```python
# Python files:
snake_case.py               ✅
test_snake_case.py         ✅ (for tests)

# React files:
PascalCase.tsx             ✅ (components)
camelCase.ts               ✅ (utilities)
useCamelCase.ts            ✅ (hooks)

# Config files:
kebab-case.yaml            ✅
.env                       ✅
```

### NEVER Use:
```python
File1.py                   ❌
my-python-file.py          ❌
MyPythonFile.py            ❌
test1.py, test2.py         ❌
final_v2_updated.py        ❌
```

## 🧹 KEEPING CODE CLEAN

### 1. One File, One Purpose:
```python
# ✅ GOOD:
backend/app/models/nodes.py          # ONLY Node model
backend/app/models/statements.py     # ONLY Statement model

# ❌ BAD:
backend/app/models.py                # All models in one file
backend/app/all_models.py            # Multiple purposes
```

### 2. No Temporary Files:
```python
# NEVER CREATE:
temp.py
test_quick.py
debug.py
scratch.py
todo.txt
notes.md
```

### 3. No Duplicate Implementations:
```python
# If pipeline exists in:
backend/app/pipeline/

# NEVER create:
backend/pipeline.py         ❌
backend/app/pipeline_v2/    ❌
backend/new_pipeline/        ❌
```

## 📝 CHECKLIST BEFORE EVERY FILE OPERATION

```markdown
□ Am I in the correct directory structure?
□ Does this file already exist?
□ Is this the RIGHT location per structure above?
□ Am I updating instead of duplicating?
□ Is my filename following conventions?
□ Is this a permanent file (not temp/test)?
□ Am I maintaining the clean structure?
```

## 🚫 IF YOU'RE ABOUT TO CREATE THESE, STOP!

```bash
/app.py                          # Should be backend/app/main.py
/src/                            # Should be frontend/src/ or backend/app/
/test.py                         # Should be in tests/ folder
/main2.py                        # Should update main.py
/pipeline_working.py             # Should update pipeline.py
/models_fixed.py                 # Should update models.py
/anything_old.py                 # Don't keep old versions
/anything_backup.py              # Don't create backups
/anything_v2.py                  # Don't version filenames
/random_test.py                  # Tests go in tests/ folder
```

## 💡 REMEMBER:

> **"A place for everything, and everything in its place"**

- The structure is DEFINED. Follow it EXACTLY.
- When in doubt, CHECK the structure above.
- Update > Duplicate
- Clean > Quick
- Organized > Scattered

## 🎯 SUCCESS METRICS:

Your file structure is CORRECT when:
- ✅ No files in root except docker-compose.yml, README.md
- ✅ All Python code under backend/app/
- ✅ All tests in designated tests/ folders
- ✅ No duplicate files with numbers or "old"/"new"
- ✅ No temporary test files scattered around
- ✅ Every file has ONE clear purpose
- ✅ Structure matches EXACTLY as defined above

---

# ENFORCEMENT: 
**BEFORE CREATING ANY FILE, RE-READ THIS SECTION**
**IF UNSURE WHERE A FILE GOES, ASK THE USER FIRST**
**NEVER CREATE FILES "JUST TO TEST" - USE THE PROPER TESTS FOLDER**
