@echo off
echo ========== 安装依赖 ==========
pip install requests pytest pyyaml allure-pytest logging
echo ========== 运行测试用例 ==========
pytest ./test_case/test_pay.py --alluredir=./allure-results
::echo ========== 生成Allure报告 ==========
::allure serve ./allure-results
::pause