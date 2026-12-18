pipeline {
    agent any

    // Amélioration : le pipeline se déclenche seul à chaque nouveau commit
    // (scrutation du dépôt toutes les ~5 minutes) et chaque nuit.
    triggers {
        pollSCM('H/5 * * * *')
        cron('H 2 * * *')
    }

    options {
        timeout(time: 15, unit: 'MINUTES')
        buildDiscarder(logRotator(numToKeepStr: '20'))
    }

    stages {
        stage('Build') {
            steps {
                sh 'python3 -m venv venv'
                sh './venv/bin/python -m pip install -r requirements.txt'
            }
        }
        stage('Qualité (PyLint)') {
            steps {
                // Rapport texte archivé + format "parseable" ; le build passe
                // en UNSTABLE (et non en échec) si la note descend sous 8/10.
                sh './venv/bin/pylint *.py test/*.py --output-format=parseable --exit-zero > pylint-report.txt'
                sh 'tail -3 pylint-report.txt'
                script {
                    def code = sh(returnStatus: true, script: './venv/bin/pylint *.py test/*.py > /dev/null')
                    if (code != 0) { unstable('Note PyLint inférieure au seuil') }
                }
            }
            post {
                always { archiveArtifacts artifacts: 'pylint-report.txt', allowEmptyArchive: true }
            }
        }
        stage('Test') {
            steps {
                sh 'rm -rf test-reports/ htmlcov/'
                sh './venv/bin/python -m coverage run -m xmlrunner -o test-reports/'
                sh './venv/bin/python -m coverage report -m'
                sh './venv/bin/python -m coverage html'
            }
            post {
                always {
                    junit '**/test-reports/*.xml'
                    archiveArtifacts artifacts: 'htmlcov/**', allowEmptyArchive: true
                }
            }
        }
        stage('Démonstration') {
            steps {
                sh './venv/bin/python PowerGrid.py terrains/t1.txt -s toutes -i resultat_t1.png'
                sh './venv/bin/python PowerGrid.py terrains/t2.txt -s toutes -i resultat_t2.png'
            }
            post {
                success { archiveArtifacts artifacts: 'resultat_*.png' }
            }
        }
    }
}
