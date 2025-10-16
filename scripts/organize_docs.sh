#!/bin/bash

# Mantener en root (archivos importantes)
ROOT_KEEP=(
    "README.md"
    "CLAUDE.md"
    "CLAUDE-CODE-FILE-RULES.md"
    "QUICKSTART.md"
)

# Mover a docs/guides/
GUIDES=(
    "life-os-quick-reference.md"
    "life-os-v2-whats-new.md"
    "TECHNICAL-IMPLEMENTATION-GUIDE.md"
    "TESTING_GUIDE.md"
    "START-HERE-CLAUDE-CODE.md"
)

# Mover a docs/reports/ (reportes de sesiones)
REPORTS=(
    "FINAL_100_PERCENT_REPORT.md"
    "FINAL_STATUS_REPORT.md"
    "TEST_FIXING_STATUS.md"
    "EXECUTIVE_SUMMARY.md"
    "SIMPLIFIED_ARCHITECTURE.md"
    "TEST_EXECUTION_REPORT.md"
    "SYSTEM_STATUS_COMPLETE_2025-10-15.md"
    "TEST_RESULTS_FINAL_2025-10-14.md"
    "VALIDATION_REPORT.md"
)

# Mover a docs/archive/ (documentos obsoletos)
ARCHIVE=(
    "COMPLETE_SYSTEM_FINAL.md"
    "DOCUMENTATION-INDEX.md"
    "EXPECTED_TEST_RESULTS.md"
    "FASE_3_FRONTEND_COMPLETE.md"
    "FASE_4_REPRESENTATION_LAYER_COMPLETE.md"
    "FINAL_100_PERCENT_COMPLETE.md"
    "FINAL_SYSTEM_STATUS.md"
    "IMPLEMENTATION_STATUS.md"
    "PIPELINE_COMPLETE.md"
    "PRODUCTION_READINESS_COMPLETE.md"
    "sample-test-data.md"
)

# Crear directorios
mkdir -p backend/docs/{guides,reports,archive}

# Mover guides
for file in "${GUIDES[@]}"; do
    [ -f "$file" ] && mv "$file" backend/docs/guides/ && echo "Moved $file -> docs/guides/"
done

# Mover reports
for file in "${REPORTS[@]}"; do
    [ -f "$file" ] && mv "$file" backend/docs/reports/ && echo "Moved $file -> docs/reports/"
done

# Mover archive
for file in "${ARCHIVE[@]}"; do
    [ -f "$file" ] && mv "$file" backend/docs/archive/ && echo "Moved $file -> docs/archive/"
done

echo ""
echo "✅ Documentos organizados correctamente"
