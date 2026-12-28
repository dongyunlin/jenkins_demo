
pipeline {
    agent any

    stages {

        stage('Checkout') {
            steps {
                echo '拉取测试项目'
                checkout scm
            }
        }

        stage('Build') {
            steps {
                echo '构建 Python 测试镜像'

                sh '''
                    docker build \
                        -t pytest-demo:${BUILD_NUMBER} .
                '''
            }
        }

        stage('Pytest') {
            steps {
                sh '''
                    rm -rf reports
                    mkdir -p reports

                    docker run \
                        --name pytest-${BUILD_NUMBER} \
                        pytest-demo:${BUILD_NUMBER}

                    TEST_STATUS=$?

                    docker cp \
                        pytest-${BUILD_NUMBER}:/app/reports/. \
                        reports/

                    docker rm pytest-${BUILD_NUMBER}

                    exit $TEST_STATUS
                '''
            }
        }
    }

    post {
        always {
            script {
                if (fileExists('reports/junit.xml')) {
                    junit(
                        allowEmptyResults: true,
                        testResults: 'reports/junit.xml'
                    )
                }

                if (fileExists('reports/allure-results')) {
                    allure([
                        includeProperties: false,
                        jdk: '',
                        results: [[
                            path: 'reports/allure-results'
                        ]]
                    ])
                }
            }
        }

        success {
            echo '测试执行成功'
        }

        failure {
            echo '测试执行失败'
        }
    }
}
