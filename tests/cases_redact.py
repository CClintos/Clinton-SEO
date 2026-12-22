"""lead_report.py --redact must keep dates (found while building M2) and still mask phone numbers."""
from harness import run_script, tempdir, test


@test
def redact_keeps_dates_and_masks_phones():
    d = tempdir()
    (d / "in.csv").write_text("date,type,page,value\n2026-11-03,call,/a ring 0412 345 678,1\n03-11-2026,form,/b (02) 9123 4567,2\n"
                              "2026-11-04 0412345678,form,/c +61 412 345 678,3\n2026-11-05 09:15,form,/d 1300 123 456,4\n", encoding="utf-8")
    run_script("lead_report.py", d / "in.csv", "--redact", d / "out.csv")
    text = (d / "out.csv").read_text(encoding="utf-8")
    for keep in ("2026-11-03", "03-11-2026", "2026-11-04", "2026-11-05 09:15"):
        assert keep in text, text
    for leak in ("0412", "9123", "412 345", "1300"):
        assert leak not in text, text
    assert text.count("[phone]") == 5, text
