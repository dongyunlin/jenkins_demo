
pipeline {
    agent any

    options {
        // 禁止同一个 Job 并发执行
        disableConcurrentBuilds()

        // 保留最近 20 次构建
        buildDiscarder(
            logRotator(
                numToKeepStr: '20',
                artifactNumToKeepStr: '10'
            )
        )

        // 设置流水线超时时间
        timeout(time: 30, unit: 'MINUTES')

        // 时间戳
        timestamps()
    }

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
            description: 'Pytest marker，例如 smoke；留空表示不额外过滤'
        )

        booleanParam(
            name: 'GENERATE_ALLURE',
            defaultValue: true,
            description: '是否发布 Allure 报告'
        )
    }

    environment {
        IMAGE_NAME = 'test-api'
        IMAGE_TAG = "${BUILD_NUMBER}"
        REPORT_DIR = 'reports'
    }

    stages {

        // 1. 拉取代码
        stage('Checkout') {
            steps {
                checkout scm

                echo '代码拉取成功'
            }
        }

        // 2. 参数校验
        stage('Validate Parameters') {
            steps {
                script {
                    if (params.TEST_MARK &&
                        !(params.TEST_MARK ==~ /^[a-zA-Z0-9_-]+$/)) {
                        error('TEST_MARK 只能包含字母、数字、下划线和连字符')
                    }
                }

                echo "测试环境：${params.TEST_ENV}"
                echo "测试模块：${params.TEST_MODULE}"
                echo "测试标记：${params.TEST_MARK}"
            }
        }

        // 3. 构建 Docker 镜像
        stage('Build Docker Image') {
            steps {
                sh '''
                    docker build \
                        -t ${IMAGE_NAME}:${IMAGE_TAG} \
                        -t ${IMAGE_NAME}:latest \
                        .
                '''
            }
        }

        // 4. 执行自动化测试
        stage('Run API Tests') {
            steps {
                script {
                    // 每次构建先清理旧报告
                    sh '''
                        rm -rf reports
                        mkdir -p reports
                    '''

                    withCredentials([
                        string(
                            credentialsId: 'api-token',
                            variable: 'API_TOKEN'
                        ),

                        usernamePassword(
                            credentialsId: 'test-db-account',
                            usernameVariable: 'DB_USERNAME',
                            passwordVariable: 'DB_PASSWORD'
                        )
                    ]) {

                        // Docker 环境变量
                        withEnv([
                            "TEST_ENV=${params.TEST_ENV}",
                            "TEST_MODULE=${params.TEST_MODULE}",
                            "TEST_MARK=${params.TEST_MARK}",
                            "TEST_API_TOKEN=${API_TOKEN}",
                            "TEST_DB_USERNAME=${DB_USERNAME}",
                            "TEST_DB_PASSWORD=${DB_PASSWORD}"
                        ]) {

                            // 捕获测试退出码，确保失败后仍能收集报告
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
                                        -v "$WORKSPACE/reports:/app/reports" \
                                        ${IMAGE_NAME}:${IMAGE_TAG}
                                '''
                            )

                            if (testExitCode != 0) {
                                currentBuild.result = 'FAILURE'
                                echo "自动化测试失败，退出码：${testExitCode}"
                            }
                        }
                    }
                }
            }
        }

        // 5. 发布 JUnit 报告
        stage('Publish JUnit Report') {
            steps {
                script {
                    if (fileExists('reports/junit.xml')) {
                        junit(
                            allowEmptyResults: true,
                            testResults: 'reports/junit.xml'
                        )
                    } else {
                        echo '未找到 JUnit 测试报告'
                    }
                }
            }
        }

        // 6. 发布 Allure 报告
        stage('Publish Allure Report') {
            when {
                expression {
                    return params.GENERATE_ALLURE
                }
            }

            steps {
                script {
                    if (fileExists('reports/allure-results')) {
                        allure([
                            includeProperties: false,
                            jdk: '',
                            results: [
                                [path: 'reports/allure-results']
                            ]
                        ])
                    } else {
                        echo '未找到 Allure 测试结果'
                    }
                }
            }
        }
    }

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

        aborted {
            echo '流水线被中止'
        }
    }
}
