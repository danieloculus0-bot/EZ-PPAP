from pathlib import Path
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill
def main():
    out = Path.home()/".ezppap"/"demo"
    out.mkdir(parents=True,exist_ok=True)
    w=Workbook()
    for i,name in enumerate(("Synthetic PSW","Synthetic Dimensional Results","Synthetic Control Plan")):
        s=w.active if i==0 else w.create_sheet()
        s.title=name
        for row,label in enumerate(("Part Number","Part Name","Revision","Supplier Name","Drawing Number","Submission Level"),1):
            s.cell(row,1,label).font=Font(bold=True)
            s.cell(row,2).fill=PatternFill("solid",fgColor="DDEEDD")
        s.column_dimensions["A"].width=24
        s.column_dimensions["B"].width=35
        s["D10"]="=1+1"
    target=out/"synthetic_ppap.xlsx"
    w.save(target)
    print(target)
if __name__=="__main__":main()
