pipeline {
    agent any

    parameters {
        choice(
            name: 'TEST_SUITE',
            choices: ['all', 'api', 'smoke', 'authorization'],
            description: 'Which Petstore tests to run'
        )
    }

    stages {
        stage('Checkout') {
            steps {
                checkout scm
            }
        }

        stage('Install and test') {
            steps {
                dir('Automation/petstore-automation') {
                    sh '''
                        python3 -m venv .venv
                        .venv/bin/python -m pip install -r requirements.txt
                        mkdir -p results

                        case "$TEST_SUITE" in
                          all)           .venv/bin/python -m pytest --junitxml=results/junit.xml ;;
                          api)           .venv/bin/python -m pytest -m api --junitxml=results/junit.xml ;;
                          smoke)         .venv/bin/python -m pytest -m smoke --junitxml=results/junit.xml ;;
                          authorization) .venv/bin/python -m pytest -m authorization --junitxml=results/junit.xml ;;
                          *) echo "Unsupported test selection"; exit 1 ;;
                        esac
                    '''
                }
            }
        }
    }

    post {
        always {
            junit allowEmptyResults: true,
                  testResults: 'Automation/petstore-automation/results/junit.xml'
            archiveArtifacts allowEmptyArchive: true,
                            artifacts: 'Automation/petstore-automation/report.html, Automation/petstore-automation/pytest.log, Automation/petstore-automation/results/junit.xml'
        }
    }
}
