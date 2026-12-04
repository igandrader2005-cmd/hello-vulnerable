pipeline {
    agent any

    environment {
        IMAGE     = 'hello-vulnerable'
        CONTAINER = 'hello-vulnerable-app'
        NETWORK   = 'devsecops'
    }

    stages {
        stage('Build') {
            steps {
                echo 'Construyendo la imagen Docker...'
                sh 'docker build -t ${IMAGE}:${BUILD_NUMBER} -t ${IMAGE}:latest .'
            }
        }

        stage('Test') {
            steps {
                echo 'Ejecutando pruebas unitarias...'
                sh 'docker run --rm ${IMAGE}:${BUILD_NUMBER} python -m pytest -v'
            }
        }

        stage('Analyze') {
            steps {
                echo 'Analisis estatico con SonarQube...'
                catchError(buildResult: 'SUCCESS', stageResult: 'UNSTABLE') {
                    withSonarQubeEnv('SonarQube') {
                        sh '''
                            docker run --rm -u root --network ${NETWORK} \
                              --volumes-from jenkins -w "${WORKSPACE}" \
                              -e SONAR_HOST_URL="${SONAR_HOST_URL}" \
                              -e SONAR_TOKEN="${SONAR_AUTH_TOKEN}" \
                              sonarsource/sonar-scanner-cli \
                              -Dsonar.projectKey=hello-vulnerable \
                              -Dsonar.projectName=hello-vulnerable \
                              -Dsonar.sources=. \
                              -Dsonar.exclusions=reports/**,.scannerwork/**
                        '''
                    }
                }
            }
        }

        stage('Deploy') {
            steps {
                echo 'Desplegando en entorno de prueba (accesible para ZAP)...'
                sh '''
                    docker network inspect ${NETWORK} >/dev/null 2>&1 || docker network create ${NETWORK}
                    docker rm -f ${CONTAINER} || true
                    docker run -d --name ${CONTAINER} --network ${NETWORK} -p 5000:5000 ${IMAGE}:${BUILD_NUMBER}
                    sleep 5
                    docker exec ${CONTAINER} python -c "import urllib.request; print(urllib.request.urlopen('http://localhost:5000/hello?name=TEST').read().decode())"
                '''
            }
        }

        stage('Security Test') {
            stages {
                stage('Dependency-Check') {
                    steps {
                        catchError(buildResult: 'SUCCESS', stageResult: 'UNSTABLE') {
                            withCredentials([string(credentialsId: 'nvd-api-key', variable: 'NVD_API_KEY')]) {
                                sh '''
                                    mkdir -p reports
                                    docker run --rm -u root --volumes-from jenkins -w "${WORKSPACE}" \
                                      -v dependency-check-data:/usr/share/dependency-check/data \
                                      owasp/dependency-check:latest \
                                      --scan . --exclude "reports/**" \
                                      --format HTML --format XML --format JSON --out reports \
                                      --project hello-vulnerable --enableExperimental \
                                      --nvdApiKey "${NVD_API_KEY}"
                                '''
                            }
                            dependencyCheckPublisher pattern: 'reports/dependency-check-report.xml'
                        }
                    }
                }

                stage('pip-audit (complemento)') {
                    steps {
                        catchError(buildResult: 'SUCCESS', stageResult: 'UNSTABLE') {
                            sh '''
                                mkdir -p reports
                                docker run --rm -u root --volumes-from jenkins -w "${WORKSPACE}" python:3.11-slim \
                                  sh -c "pip install -q pip-audit && pip-audit -r requirements.txt > reports/pip-audit.txt; true"
                                cat reports/pip-audit.txt
                            '''
                        }
                    }
                }

                stage('OWASP ZAP') {
                    steps {
                        catchError(buildResult: 'SUCCESS', stageResult: 'UNSTABLE') {
                            sh '''
                                mkdir -p reports
                                docker rm -f zap-scan || true
                                docker run --name zap-scan --network ${NETWORK} -u root zaproxy/zap-stable \
                                  sh -c "mkdir -p /zap/wrk && zap-full-scan.py -t http://${CONTAINER}:5000 -r zap-report.html -J zap-report.json -m 2 -T 10 -I" || true
                                docker cp zap-scan:/zap/wrk/zap-report.html reports/zap-report.html
                                docker cp zap-scan:/zap/wrk/zap-report.json reports/zap-report.json
                                docker rm -f zap-scan
                            '''
                        }
                    }
                }
            }
        }
    }

    post {
        always {
            archiveArtifacts artifacts: 'reports/**', allowEmptyArchive: true
        }
        success { echo 'Pipeline finalizado. App en http://localhost:5000/hello?name=TEST' }
        failure { echo 'El pipeline fallo. Revisar el Console Output.' }
    }
}
