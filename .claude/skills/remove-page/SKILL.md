---
name: remove-page
description: Remove a page from this Streamlit app cleanly - deletes the page file, unregisters it from app_pages/menu.py, removes it from the smoke tests and fixes every st.page_link, docs and README reference, then offers to delete helpers and data only that page used. Use when the user asks to remove, delete or drop a page (for example a sample page).
argument-hint: "<page title, variable name or path>"
---

# Remove a page

## 1. Identify the page
Match `$ARGUMENTS` against the `st.Page(...)` entries in `app_pages/menu.py` (title, variable name or path).
If it matches more than one page or none, ask the user. To remove several pages, run the steps for each page, then verify once at the end.

Guard rails:
- **Never** remove `login_page` or `home_page`. They are the `default=True` pages that the navigation needs.
- Before you remove `user_management_page`, warn the user that admins will have no way to manage users in the app, and continue only if they confirm.

## 2. Find every reference
Search the whole repo (not only `app_pages/`) for these three:
- the path, e.g. `app_pages/samples/chat_page.py`, which also catches `st.page_link` / `st.switch_page` calls;
- the `st.Page` variable name, e.g. `chat_page`;
- the title, e.g. `"Chat"`, in prose (README, docs pages, `static/home.html`).

Typical places in this project:

| File | What to change |
|---|---|
| `app_pages/menu.py` | Delete the `st.Page(...)` definition and its entries in the menu functions. Remove a menu key whose list is now empty. |
| `tests/test_smoke.py` | Remove it from `SAMPLE_PAGES` / `ADMIN_PAGES`, from the showcase `parametrize` list, and its helper names from `test_helper_reference_is_complete` if their module goes. |
| `app_pages/home/home_page.py` | Delete its `st.page_link` and any icon import that is now unused. If a "samples" or "docs" grid is now empty, remove the heading too. |
| `app_pages/docs/*_page.py` | The docs pages form a Previous / Next chain. Re-link the neighbours so the chain stays unbroken. |
| other pages | e.g. `app_pages/samples/widgets_page.py` links to the Layout page. |
| `README.md`, `app_pages/docs/overview_page.py`, `static/home.html` | Prose that lists the page. Edit the sentence, don't leave a dangling list. |

## 3. Delete the file
Delete the page file. If its folder is now empty, delete the folder too.

## 4. Handle orphans: ask first
For each module the page imported from `lib/`, and each `workspace/` data file it used, check whether anything else still uses it.
Known pairs:

| Page | Only used by it (check again) |
|---|---|
| Forms & CRUD | `lib/json_store.py`, `workspace/sample_items.json` |
| Charts, Data | `lib/sample_data.py` (shared by both) |
| Widgets, Layout, Data, Charts, Diagrams | `lib/demo_lib.py` (shared by all showcase pages) |
| Docs pages | `lib/docs_lib.py` |

Show the user the list of orphans and **ask before deleting** them, because shared helpers may be wanted later.
If a `lib` module is deleted, also update `app_pages/docs/helpers_page.py` (if it exists):
remove its import and the tab or `api_reference(...)` block that documents it, the names in `test_helper_reference_is_complete`, and the
README layout table. Unused icon constants in `lib/icons.py` are harmless. Leave them in place unless the user asks.

## 5. Verify
1. Search again for the path and the variable name. Nothing should be left except history in git.
2. Run `python -m pytest tests -q` and fix any failure.
3. Report the files you deleted and changed, and the orphans you kept.
