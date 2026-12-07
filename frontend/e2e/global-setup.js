// 每次 E2E 執行前清空 pvp1a2b_e2e 的資料（保留表；webServer 會先啟動並建表），避免上次留下的等待中房間被配對到
import { execFileSync } from 'node:child_process'

export const E2E_DATABASE_URL = 'mysql+pymysql://pvp:pvp@127.0.0.1:3307/pvp1a2b_e2e?charset=utf8mb4'

const RESET = `
import sys
from sqlalchemy import create_engine, text
engine = create_engine(sys.argv[1])
with engine.begin() as conn:
    conn.execute(text("SET FOREIGN_KEY_CHECKS = 0"))
    for (table,) in conn.execute(text("SHOW TABLES")).all():
        conn.execute(text(f"TRUNCATE TABLE \`{table}\`"))
    conn.execute(text("SET FOREIGN_KEY_CHECKS = 1"))
`

export default function globalSetup() {
  execFileSync('uv', ['run', 'python', '-c', RESET, E2E_DATABASE_URL], {
    cwd: new URL('../../backend', import.meta.url).pathname,
    stdio: 'inherit',
  })
}
