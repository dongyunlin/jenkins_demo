
pipeline {
    agent any

    options {
        // 禁止同一个 Job 并发执行
        disableConcurrentBuilds()

        // 保留最近 20 次构建，最多保留 10 份构建产物
        buildDiscarder(
            logRotator(
                numToKeepStr: '20',
                artifactNumToKeepStr: '10'
            )
        )

        // 构建超时时间
        timeout(time: 30, unit: 'MINUTES')

        // 日志显示时间戳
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
            description: '是否发布 Allure 测试报告'
        )
    }

    environment {
        IMAGE_NAME = 'test-api'
        IMAGE_TAG = "${BUILD_NUMBER}"
    }

    stages {

        // ==========================================
        // 1. 拉取代码
        // ==========================================
        stage('Checkout') {
            steps {
                checkout scm

                echo '代码拉取成功'
            }
        }

        // ==========================================
        // 2. 参数校验
        // ==========================================
        stage('Validate Parameters') {
            steps {
                script {
                    if (!(params.TEST_ENV in [
                        'dev',
                        'test',
                        'staging'
                    ])) {
                        error('非法测试环境')
                    }

                    if (!(params.TEST_MODULE in [
                        'all',
                        'login',
                        'goods',
                        'order'
                    ])) {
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

        // ==========================================
        // 3. 构建 Docker 镜像
        // ==========================================
        stage('Build Docker Image') {
            steps {
                sh '''
                    echo "========== 构建 Docker 镜像 =========="

                    docker build \
                        -t "$IMAGE_NAME:$IMAGE_TAG" \
                        .
                '''

                echo "Docker 镜像构建成功：${IMAGE_NAME}:${IMAGE_TAG}"
            }
        }

        // ==========================================
        // 4. 执行自动化测试
        // ==========================================
        stage('Run API Tests') {
            steps {
                script {

                    // 清理旧报告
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
                                    set +e

                                    CONTAINER_NAME="pytest-${BUILD_NUMBER}"

                                    echo "========== 启动测试容器 =========="

                                    docker rm -f "$CONTAINER_NAME" \
                                        >/dev/null 2>&1 || true

                                    docker run \
                                        --name "$CONTAINER_NAME" \
                                        -e TEST_ENV \
                                        -e TEST_MODULE \
                                        -e TEST_MARK \
                                        -e TEST_API_TOKEN="$API_TOKEN" \
                                        -e TEST_DB_USERNAME="$DB_USERNAME" \
                                        -e TEST_DB_PASSWORD="$DB_PASSWORD" \
                                        "$IMAGE_NAME:$IMAGE_TAG"

                                    TEST_EXIT_CODE=$?

                                    echo "========== Pytest 执行结束 =========="
                                    echo "Pytest 退出码：$TEST_EXIT_CODE"

                                    echo "========== 从容器复制测试报告 =========="

                                    docker cp \
                                        "$CONTAINER_NAME:/app/reports/." \
                                        "$WORKSPACE/reports/" \
                                        || echo "报告复制失败或容器中没有报告"

                                    echo "========== 删除测试容器 =========="

                                    docker rm -f "$CONTAINER_NAME" \
                                        >/dev/null 2>&1 || true

                                    exit "$TEST_EXIT_CODE"
                                '''
                            )

                            echo "Pytest 退出码：${testExitCode}"

                            // 检查报告文件
                            sh '''
                                echo "========== Jenkins 报告目录 =========="

                                ls -lah reports || true

                                echo "========== Allure 报告文件 =========="

                                if [ -d reports/allure-results ]; then
                                    find reports/allure-results \
                                        -maxdepth 1 \
                                        -type f | head -20
                                else
                                    echo "Allure 结果目录不存在"
                                fi

                                echo "========== JUnit 报告文件 =========="

                                if [ -s reports/junit.xml ]; then
                                    echo "JUnit 报告生成成功"
                                else
                                    echo "JUnit 报告不存在或为空"
                                fi
                            '''

                            // 记录测试失败，但不立即中断 Pipeline
                            if (testExitCode != 0) {
                                currentBuild.result = 'FAILURE'

                                echo """
                                自动化测试执行失败！
                                Pytest 退出码：${testExitCode}
                                """
                            }
                        }
                    }
                }
            }
        }

        // ==========================================
        // 5. 发布 JUnit 报告
        // ==========================================
        stage('Publish JUnit Report') {
            steps {
                script {
                    if (fileExists('reports/junit.xml')) {

                        if (
                            sh(
                                returnStatus: true,
                                script: 'test -s reports/junit.xml'
                            ) == 0
                        ) {
                            junit(
                                testResults: 'reports/junit.xml',
                                allowEmptyResults: false
                            )

                            echo 'JUnit 报告发布成功'

                        } else {
                            echo 'JUnit 报告文件为空'
                            currentBuild.result = 'FAILURE'
                        }

                    } else {
                        echo 'JUnit 报告文件不存在'
                        currentBuild.result = 'FAILURE'
                    }
                }
            }
        }

        // ==========================================
        // 6. 发布 Allure 报告
        // ==========================================
        stage('Publish Allure Report') {

            when {
                expression {
                    return params.GENERATE_ALLURE
                }
            }

            steps {
                script {

                    int allureExists = sh(
                        returnStatus: true,
                        script: '''
                            test -d reports/allure-results &&
                            find reports/allure-results \
                                -type f \
                                -print -quit | grep -q .
                        '''
                    )

                    if (allureExists == 0) {

                        allure([
                            includeProperties: false,
                            jdk: '',
                            results: [
                                [
                                    path: 'reports/allure-results'
                                ]
                            ]
                        ])

                        echo 'Allure 报告发布成功'

                    } else {
                        echo 'Allure 测试结果不存在，跳过报告发布'
                    }
                }
            }
        }
    }

    // ==========================================
    // 7. Pipeline 结束处理
    // ==========================================
    post {

        always {
            echo '======================================'
            echo '自动化测试流水线执行结束'
            echo "构建编号：${BUILD_NUMBER}"
            echo "构建结果：${currentBuild.currentResult}"
            echo '======================================'

            // 保留报告文件作为构建产物
            archiveArtifacts(
                artifacts: 'reports/**',
                allowEmptyArchive: true,
                fingerprint: true
            )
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
