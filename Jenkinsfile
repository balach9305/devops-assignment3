pipeline {
    agent any

    options {
        skipDefaultCheckout(true)
        disableConcurrentBuilds()
        timestamps()
    }

    triggers {
        githubPush()
    }

    environment {
        APP_IMAGE = 'assignment3-app'
        TEST_IMAGE = 'assignment3-tests'
        EMAIL_TO = 'balach.5455@gmail.com'
    }

    stages {

        stage('Code Linting') {
            steps {
                deleteDir()
                checkout scm

                sh '''
                    docker run --rm \
                    -v "$WORKSPACE:/src:ro" \
                    -w /src \
                    python:3.12-slim \
                    sh -c "pip install ruff &&
                    ruff check --no-cache app.py tests/"
                '''
            }
        }

        stage('Code Build') {
            steps {
                sh '''
                    docker run --rm \
                    -v "$WORKSPACE:/src:ro" \
                    python:3.12-slim \
                    sh -c "pip install -r /src/requirements.txt &&
                    cp /src/app.py /tmp/app.py &&
                    python -m compileall /tmp/app.py"
                '''
            }
        }

        stage('Containerized Deployment') {
            steps {
                script {
                    docker.build(env.APP_IMAGE)
                }

                withCredentials([
                    string(
                        credentialsId: 'student-db-password',
                        variable: 'DB_PASSWORD'
                    )
                ]) {
                    sh '''
                        docker network inspect assignment3-net \
                        >/dev/null 2>&1 ||
                        docker network create assignment3-net

                        docker rm -f student-app student-db || true

                        docker volume create assignment3-data

                        set +x
                        export POSTGRES_PASSWORD="$DB_PASSWORD"

                        docker run -d \
                        --name student-db \
                        --network assignment3-net \
                        -e POSTGRES_DB=students \
                        -e POSTGRES_USER=studentuser \
                        -e POSTGRES_PASSWORD \
                        -v assignment3-data:/var/lib/postgresql/data \
                        postgres:16

                        timeout 60 sh -c 'until
                        docker exec student-db pg_isready \
                        -U studentuser -d students;
                        do sleep 2; done'

                        docker run -d \
                        --name student-app \
                        --network assignment3-net \
                        -e DB_HOST=student-db \
                        -e DB_PASSWORD \
                        -p 8085:5000 \
                        "$APP_IMAGE"

                        set -x

                        timeout 60 sh -c 'until
                        curl -fsS http://localhost:8085/health;
                        do sleep 2; done'

                        curl -fsS http://localhost:8085/ \
                        >/dev/null

                        docker ps
                    '''
                }
            }
        }

        stage('Containerized Selenium Testing') {
            steps {
                script {
                    docker.build(
                        env.TEST_IMAGE,
                        '-f Dockerfile.test .'
                    )
                }

                sh '''
                    mkdir -p reports

                    docker run --rm \
                    --network assignment3-net \
                    --user "$(id -u):$(id -g)" \
                    -e APP_URL=http://student-app:5000 \
                    -v "$WORKSPACE/reports:/reports" \
                    "$TEST_IMAGE"
                '''
            }
        }
    }

    post {
        always {
            script {
                if (fileExists('reports/report.xml')) {
                    junit 'reports/report.xml'
                } else {
                    sh 'mkdir -p reports'

                    writeFile(
                        file: 'reports/report.xml',
                        text: '''<testsuite name="Pipeline"
                        tests="1" skipped="1"
                        failures="0" errors="0">
                        <testcase name="Selenium">
                        <skipped message="Selenium was not completed"/>
                        </testcase>
                        </testsuite>'''
                    )
                }
            }

            archiveArtifacts(
                artifacts: 'reports/report.xml',
                allowEmptyArchive: false
            )


	script { 
            stage('Email Notification') {
                emailext(
                    to: "${EMAIL_TO}",
                    subject: "Assignment 3 - Build #${BUILD_NUMBER} - ${currentBuild.currentResult}",
                    body: """
                    Build Number: ${BUILD_NUMBER}
                    Status: ${currentBuild.currentResult}
                    Build URL: ${BUILD_URL}

                    Selenium test report is attached.
                    """,
                    attachmentsPattern: 'reports/report.xml'
                )
            }
        }
    }
}
}
