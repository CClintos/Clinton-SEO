# Elementor and page builders: implementation notes

- Heading levels are chosen per widget: confirm one H1 per page and real headings, not styled text.
- Builder bloat slows pages: limit widgets, use global styles, compress images, disable unused features.
- Edit through the builder; never hand edit generated CSS files.
- Mobile layouts have their own settings: check the tap to call button and form on mobile.
- Use global templates for header and footer.

## Always
- Backup and rollback plan first (references/06). Owner approves live changes.
- Snapshot before and after: scripts/seo_diff.py.
- Test the enquiry form end to end after any change.
