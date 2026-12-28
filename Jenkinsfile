
pipeline {
    agent any

    // =========================
    // 1. 流水线配置
    // =========================
    options {
        // 禁止并发构建
        disableConcurrentBuilds()

        // 保留最近 20 次构建
        buildDiscarder(
            logRotator(
                numToKeepStr: '20',
                artifactNumToKeepStr: '10'
            )
        )

        // 最大执行时间
        timeout(time: 30, unit: 'MINUTES')

        // 控制台时间戳
        timestamps()
    }

    // =========================
    // 2. 构建参数
    // =========================
    parameters {
        choice(
            name: 'TEST_ENV',
            choices: ['dev', 'test', 'staging'],
            description: '选择测试环境'
        )

        choice(
            name: 'TEST_MODULE',
            choices: ['all', 'login', 'goods', 'order'],
            description: '选择测试模块'
        )

        string(
            name: 'TEST_MARK',
            defaultValue: '',
            description: 'Pytest Marker，例如 smoke，留空表示不额外过滤'
        )

        booleanParam(
            name: 'GENERATE_ALLURE',
            defaultValue: true,
            description: '是否发布 Allure 报告'
        )
    }

    // =========================
    // 3. 全局环境变量
    // =========================
    environment {
        IMAGE_NAME = 'test-api'
        IMAGE_TAG = "${BUILD_NUMBER}"
    }

    stages {

        // =========================
        // 4. 拉取代码
        // =========================
        stage('Checkout') {
            steps {
                checkout scm

                echo '代码拉取成功'
            }
        }

        // =========================
        // 5. 参数校验
        // =========================
        stage('Validate Parameters') {
            steps {
                script {

                    if (!(params.TEST_ENV in ['dev', 'test', 'staging'])) {
                        error('非法测试环境')
                    }

                    if (!(params.TEST_MODULE in ['all', 'login', 'goods', 'order'])) {
                        error('非法测试模块')
                    }

                    if (
                        params.TEST_MARK &&
                        !(params.TEST_MARK ==~ /^[a-zA-Z0-9_-]+$/)
                    ) {
                        error('TEST_MARK 只能包含字母、数字、下划线和连字符')
                    }

                    echo "测试环境：${params.TEST_ENV}"
                    echo "测试模块：${params.TEST_MODULE}"
                    echo "测试标记：${params.TEST_MARK ?: '无'}"
                    echo "生成 Allure：${params.GENERATE_ALLURE}"
                }
            }
        }

        // =========================
        // 6. 构建 Docker 镜像
        // =========================
        stage('Build Docker Image') {
            steps {
                sh '''
                    docker build \
                        -t "$IMAGE_NAME:$IMAGE_TAG" \
                        -t "$IMAGE_NAME:latest" \
                        .
                '''
            }
        }

        // =========================
        // 7. 执行自动化测试
        // =========================
        stage('Run API Tests') {
            steps {
                script {

                    // 清理历史报告
                    sh '''
                        rm -rf reports
                        mkdir -p reports
                    '''

                    // 获取 Jenkins 凭证
                    withCredentials([

                        // API Token
                        string(
                            credentialsId: 'api-token',
                            variable: 'API_TOKEN'
                        ),

                        // 数据库账号密码
                        usernamePassword(
                            credentialsId: 'test-db-account',
                            usernameVariable: 'DB_USERNAME',
                            passwordVariable: 'DB_PASSWORD'
                        )

                    ]) {

                        // 普通测试参数
                        withEnv([
                            "TEST_ENV=${params.TEST_ENV}",
                            "TEST_MODULE=${params.TEST_MODULE}",
                            "TEST_MARK=${params.TEST_MARK}"
                        ]) {

                            // 执行 Docker 测试容器
                            int testExitCode = sh(
                                returnStatus: true,
                                script: '''
                                    docker run --rm \
                                        --env TEST_ENV \
                                        --env TEST_MODULE \
                                        --env TEST_MARK \
                                        --env TEST_API_TOKEN \
                                        --env TEST_DB_USERNAME \
                                        --env TEST_DB_PASSWORD \
                                        -e TEST_API_TOKEN="$API_TOKEN" \
                                        -e TEST_DB_USERNAME="$DB_USERNAME" \
                                        -e TEST_DB_PASSWORD="$DB_PASSWORD" \
                                        -v "$WORKSPACE/reports:/app/reports" \
                                        "$IMAGE_NAME:$IMAGE_TAG"
                                '''
                            )

                            if (testExitCode != 0) {
                                currentBuild.result = 'FAILURE'

                                echo "自动化测试失败，退出码：${testExitCode}"
                            } else {
                                echo '自动化测试执行成功'
                            }
                        }
                    }
                }
            }
        }

        // =========================
        // 8. 发布 JUnit 报告
        // =========================
        stage('Publish JUnit Report') {
            steps {
                script {

                    if (fileExists('reports/junit.xml')) {

                        junit(
                            allowEmptyResults: true,
                            testResults: 'reports/junit.xml'
                        )

                        echo 'JUnit 报告发布成功'

                    } else {

                        echo '未找到 JUnit 测试报告'
                    }
                }
            }
        }

        // =========================
        // 9. 发布 Allure 报告
        // =========================
        stage('Publish Allure Report') {

            when {
                expression {
                    return params.GENERATE_ALLURE
                }
            }

            steps {
                script {

                    if (
                        fileExists('reports/allure-results') &&
                        !sh(
                            returnStatus: true,
                            script: 'test -n "$(find reports/allure-results -type f -print -quit)"'
                        )
                    ) {

                        allure([
                            includeProperties: false,
                            jdk: '',
                            results: [
                                [path: 'reports/allure-results']
                            ]
                        ])

                        echo 'Allure 报告发布成功'

                    } else {

                        echo '未找到有效的 Allure 测试结果'
                    }
                }
            }
        }
    }

    // =========================
    // 10. 流水线结束处理
    // =========================
    post {

        always {
            echo '================================'
            echo '自动化测试流水线执行结束'
            echo "构建编号：${BUILD_NUMBER}"
            echo "构建结果：${currentBuild.currentResult}"
            echo '================================'
        }

        success {
            echo '自动化测试执行成功'
        }

        failure {
            echo '自动化测试执行失败'
        }

        unstable {
            echo '自动化测试结果不稳定'
        }

        aborted {
            echo '流水线被中止'
        }

        cleanup {
            echo '流水线清理阶段结束'
        }
    }
}
