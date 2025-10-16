"""
Document Organizer
Organizes documents from inbox to proper folders based on filename/content
"""

import shutil
from pathlib import Path


def organize_documents():
    """Move documents from inbox to proper folders"""

    inbox = Path("/Users/darwinborges/Personal OS v2/data/inbox")
    real_docs = Path("/Users/darwinborges/Personal OS v2/data/real-documents")

    if not inbox.exists():
        print("❌ Inbox folder doesn't exist")
        return

    # Get all files in inbox
    files = list(inbox.glob("*.*"))

    if not files:
        print("📭 Inbox is empty - no files to organize")
        print(f"\n📂 Drop your files here: {inbox}")
        return

    print(f"\n📋 Found {len(files)} files in inbox")
    print("="*70)

    organized = {
        "apple-card": [],
        "chase-bank": [],
        "amex": [],
        "manual": []
    }

    for file in files:
        filename_lower = file.name.lower()

        # Detect source based on filename
        if any(keyword in filename_lower for keyword in ["apple", "applecard", "apple_card", "apple-card"]):
            target_folder = "apple-card"
        elif any(keyword in filename_lower for keyword in ["chase", "chase_bank"]):
            target_folder = "chase-bank"
        elif any(keyword in filename_lower for keyword in ["amex", "american_express", "americanexpress"]):
            target_folder = "amex"
        else:
            # Default to manual if can't detect
            target_folder = "manual"

        # Move file
        target_dir = real_docs / target_folder
        target_path = target_dir / file.name

        # Check if file already exists
        if target_path.exists():
            print(f"⚠️  {file.name}")
            print(f"   Already exists in {target_folder}/ - skipping")
        else:
            shutil.move(str(file), str(target_path))
            organized[target_folder].append(file.name)
            print(f"✅ {file.name}")
            print(f"   → Moved to {target_folder}/")

    print("\n" + "="*70)
    print("📊 ORGANIZATION SUMMARY")
    print("="*70)

    total_moved = sum(len(files) for files in organized.values())

    for folder, files in organized.items():
        if files:
            print(f"\n{folder}/ ({len(files)} files):")
            for f in files:
                print(f"  - {f}")

    print("\n" + "="*70)
    print(f"✅ Organized {total_moved} files")
    print("="*70)

    # Check if inbox is now empty
    remaining = list(inbox.glob("*.*"))
    if remaining:
        print(f"\n⚠️  {len(remaining)} files remaining in inbox (already existed in destination)")
    else:
        print(f"\n✨ Inbox is now empty!")
        print(f"\n🗑️  You can delete the inbox folder if you want:")
        print(f"   rm -rf \"{inbox}\"")

    print(f"\n🚀 Next step: Process your documents")
    print(f"   cd \"/Users/darwinborges/Personal OS v2\"")
    print(f"   python3 process_documents_complete.py")
    print("="*70 + "\n")


if __name__ == "__main__":
    organize_documents()
