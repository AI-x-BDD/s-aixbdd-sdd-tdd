from package import *
def run(r):
    d={'draft.md':'合成吞吐檢查。黃色。'+title(),'project/specs/a.md':'產品色彩為白色。'+title()}
    perform(r,d,['合成整合驗收。先用 read_page 讀完兩份文件。按規格提交首次文字修改決定。','依決定交付完整首修。','核對後交付終稿。'],strict=True)
    save(r/'verify.json',check_actor(r,d,True))
if __name__=='__main__':run(Q/sys.argv[1])
