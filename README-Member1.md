# PPDK • Learning Activities & Rewards
Member 1 • Sang Jianing • CSE341 Assignment 2

This integration copy contains Member 3's login branch at 0fdf996 plus the Member 1 changes. The original README describes login only. Use fictional classroom data for local demonstrations.

## Running from GitHub

The GitHub branch contains source code. On Windows, install Node.js 22 and Python 3.12+ and build the frontend once from the repository root before using the launcher.

    cd frontend
    npm ci
    npm run build
    cd ..
    .\START-GARDEN-V2.bat

The prebuilt Windows ZIP already includes frontend/dist. Both versions use port 8042. For separate development servers see Manual setup.

## Windows 快速启动
1. 保留旧版文件。旧版使用 8041，新版使用 8042。将整个 Windows ZIP 解压到一个新文件夹，保留旧文件夹作为备份。
2. 双击 START-GARDEN-V2.bat，第一次安装依赖需要联网和 Python 3.12 或以上版本。Windows 包已包含编译后的前端，无需安装 Node.js。
3. 看到 Garden V2 ready 后保持窗口打开。若浏览器没有自动打开，访问 http://127.0.0.1:8042/login 。演示账号 teacher1，密码 Teach@12345。
4. 点击 Open authorised classroom session → Aiman → Start learning。Aiman 默认高对比度，点 ◐ 可切换彩色主题。选择 Start、Practise 或 Challenge，再选练习。点 My badges 查看徽章。
5. 关闭命令行窗口即可停止。新目录默认使用全新的演示记录。如需保留上一版的记录，请先让旧版联网保存所有星星，停止旧版服务，在首次运行新版之前把旧版的 member1-demo.sqlite3 和 .demo-ready 一起复制到新目录。请保留原始文件，不要复制 .demo-env。

The standalone HTML preview uses sample profiles in memory. Refreshing clears its results. It does not test authentication or server storage.

## Manual setup (from repository root)
Use Python 3.12+ in a virtual environment and Node 22. Work on a clean demo database. Skip demo_data on an existing populated database.

    python -m pip install -r requirements.txt
    python backend/manage.py migrate
    python backend/manage.py loaddata demo_data activities
    python backend/manage.py runserver 127.0.0.1:8000 --noreload

Second terminal:

    cd frontend
    npm ci
    npm run dev -- --host 127.0.0.1 --strictPort

Sign in with the demo account above, open the classroom, select a learner, then choose Start learning. For a group checkout with Member 3's demo already loaded, migrate first and load only activities. Use the team's existing pnpm workflow if preferred. No new runtime packages are required.

Run npm run build inside frontend to generate the required frontend/dist for the Windows launcher after a source checkout. Run node preview/build.mjs there to regenerate the separate standalone preview.

## Demonstration and assessment
1. Show Picture words, Count together, What comes next?, Say what you need, Wash your hands and Being a friend. These cover the six assigned categories. Communication is a graded exercise. AAC remains a separate assistive tool.
2. In Count together, try 1 before 2, then answer 3 and 4. Observe visual retry, audio, 2/3 first-try score and two stars. Switch sound off and test again. Wash your hands has five picture steps.
3. For offline replay, load the garden first, disconnect, finish an exercise and see Stars pending. Reconnect on this page and wait for Stars saved. Refresh and check the balance. Use a fresh demo database to reproduce the evidence images.
4. For extensibility, see docs/member1/extension.md. Build, browser and API logs and screenshots are in docs/member1. Audio output quality and latency require a physical device.

5. Select each difficulty and show that the same seven activities now offer 21 sets and 87 questions or guided steps. Complete one set for each of the seven activities to unlock Garden Champion. Replaying another level of the same activity adds stars without duplicating its badge.

## Individual contribution · Sang Jianing

I implemented the shared exercise interface, visual sequences, feedback, activity and reward services, database migration and learner-specific badge collection. I connected the learner profile to Start learning and styled the teacher login and avatar screens. I reused Member 3’s authentication and classroom session code. I tested new and existing exercises together, checked duplicate submissions and validated all 21 activity sets in the browser. See [extension evidence](docs/member1/extension.md) and [integration notes](docs/member1/integration.md).

## Contribution boundary
Member 1 added the activity and reward models, migration, seed exercises, service rules, repository, child API, Vue learning and result pages, launch link, tests and integration notes. Login, authentication, learner identity and settings are inherited from Member 3. Member 2 owns the final home, AAC, break controls and integration. Member 4 owns Progress Service, reports, offline platform, deployment and video. This package includes neither their implementations nor the final group information sheet.
