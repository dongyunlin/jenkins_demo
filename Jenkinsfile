
pipeline {
    agent any

    stages {

        stage('Checkout') {
            steps {
                echo '开始拉取代码'
                checkout scm
            }
        }

        stage('Build Docker Image') {
            steps {
                echo '构建 Python 测试镜像'

                sh '''
                    docker build \
                        -t pytest-demo:${BUILD_NUMBER} .
                '''
            }
        }

        stage('Run Pytest') {
            steps {
                script {
                    sh '''
                        mkdir -p reports

                        set +e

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
    }

    post {
        always {
            junit allowEmptyResults: true,
                  testResults: 'reports/junit.xml'

            echo '自动化测试执行结束'
        }

        success {
            echo '所有测试通过'
        }

        failure {
            echo '自动化测试失败'
        }
    }
}
