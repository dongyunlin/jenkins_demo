
pipeline {
    agent any

    options {
        disableConcurrentBuilds()

        buildDiscarder(
            logRotator(
                numToKeepStr: '20',
                artifactNumToKeepStr: '10'
            )
        )

        timeout(time: 30, unit: 'MINUTES')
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
            description: 'Pytest Marker，例如 smoke'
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
    }

    stages {

        stage('Checkout') {
            steps {
                checkout scm
                echo '代码拉取成功'
            }
        }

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
                        error('TEST_MARK 格式不合法')
                    }
                }

                echo "测试环境：${params.TEST_ENV}"
                echo "测试模块：${params.TEST_MODULE}"
                echo "测试标记：${params.TEST_MARK ?: '无'}"
            }
        }

        stage('Build Docker Image') {
            steps {
                sh '''
                    docker build \
                        -t "$IMAGE_NAME:$IMAGE_TAG" \
                        .
                '''
            }
        }

        stage('Run API Tests') {
            steps {
                script {
                    // 清理历史报告，避免读取上次构建的数据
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

                        withEnv([
                            "TEST_ENV=${params.TEST_ENV}",
                            "TEST_MODULE=${params.TEST_MODULE}",
                            "TEST_MARK=${params.TEST_MARK}"
                        ]) {

                            int testExitCode = sh(
                                returnStatus: true,
                                script: '''
                                    docker run --rm \
                                        -e TEST_ENV \
                                        -e TEST_MODULE \
                                        -e TEST_MARK \
                                        -e TEST_API_TOKEN="$API_TOKEN" \
                                        -e TEST_DB_USERNAME="$DB_USERNAME" \
                                        -e TEST_DB_PASSWORD="$DB_PASSWORD" \
                                        -v "$WORKSPACE/reports:/app/reports" \
                                        "$IMAGE_NAME:$IMAGE_TAG"
                                '''
                            )

                            echo "Pytest 退出码：${testExitCode}"

                            // 检查报告文件是否生成
                            sh '''
                                echo "========== 报告目录检查 =========="
                                ls -lah reports || true

                                echo "========== Allure 结果检查 =========="
                                if [ -d reports/allure-results ]; then
                                    find reports/allure-results -maxdepth 1 -type f | head -20
                                else
                                    echo "Allure 目录不存在"
                                fi

                                echo "========== JUnit 报告检查 =========="
                                if [ -s reports/junit.xml ]; then
                                    echo "JUnit 报告已生成"
                                else
                                    echo "JUnit 报告不存在或为空"
                                fi
                            '''

                            if (testExitCode != 0) {
                                currentBuild.result = 'FAILURE'
                                echo "自动化测试失败，退出码：${testExitCode}"
                            }
                        }
                    }
                }
            }
        }

        stage('Publish JUnit Report') {
            steps {
                script {
                    int junitExists = sh(
                        returnStatus: true,
                        script: 'test -s reports/junit.xml'
                    )

                    if (junitExists == 0) {
                        junit(
                            testResults: 'reports/junit.xml',
                            allowEmptyResults: false
                        )

                        echo 'JUnit 报告发布成功'
                    } else {
                        echo '没有有效的 JUnit 报告'
                        currentBuild.result = 'FAILURE'
                    }
                }
            }
        }

        stage('Publish Allure Report') {
            when {
                expression {
                    return params.GENERATE_ALLURE
                }
            }

            steps {
                script {
                    int allureCount = sh(
                        returnStatus: true,
                        script: '''
                            test -d reports/allure-results &&
                            find reports/allure-results -type f -print -quit |
                            grep -q .
                        '''
                    )

                    if (allureCount == 0) {
                        allure([
                            includeProperties: false,
                            jdk: '',
                            results: [
                                [path: 'reports/allure-results']
                            ]
                        ])

                        echo 'Allure 报告发布成功'
                    } else {
                        echo '没有有效的 Allure 测试结果'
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

        unstable {
            echo '自动化测试结果不稳定'
        }

        aborted {
            echo '流水线被中止'
        }

        cleanup {
            echo '流水线清理结束'
        }
    }
}
