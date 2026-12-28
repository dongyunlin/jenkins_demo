
pipeline {
    agent any

    parameters {
        choice(
            name: 'ENV',
            choices: ['dev', 'test', 'staging'],
            description: '选择测试环境'
        )

        choice(
            name: 'TEST_MODULE',
            choices: ['all', 'login', 'goods', 'order'],
            description: '选择测试模块'
        )

        string(
            name: 'MARK',
            defaultValue: '',
            description: 'Pytest 测试标记'
        )

        booleanParam(
            name: 'GENERATE_ALLURE',
            defaultValue: true,
            description: '是否生成 Allure 报告'
        )
    }

    stages {

        stage('Checkout') {
            steps {
                checkout scm
            }
        }

        stage('Build') {
            steps {
                sh '''
                    docker build \
                        -t pytest-demo:${BUILD_NUMBER} .
                '''
            }
        }

        stage('Run Pytest') {
            steps {
                sh '''
                    mkdir -p reports

                    docker run --rm \
                        -v "$WORKSPACE/reports:/app/reports" \
                        -e TEST_ENV="${ENV}" \
                        -e TEST_MODULE="${TEST_MODULE}" \
                        -e TEST_MARK="${MARK}" \
                        -e GENERATE_ALLURE="${GENERATE_ALLURE}" \
                        pytest-demo:${BUILD_NUMBER}
                '''
            }
        }
    }

    post {
        always {
            junit(
                allowEmptyResults: true,
                testResults: 'reports/junit.xml'
            )

            script {
                if (params.GENERATE_ALLURE &&
                    fileExists('reports/allure-results')) {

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
    }
}
